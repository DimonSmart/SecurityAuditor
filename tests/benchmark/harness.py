#!/usr/bin/env python3
"""Development-only harness for real Luna SecurityAuditor runs."""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL = "gpt-6-luna"
BASELINE = "c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4"
VARIANTS = {
    "A1": (1, 16384), "A2": (4, 8192), "A3": (4, 16384),
    "A4": (4, 32768), "A5": (4, 65536), "A6": (8, 16384),
    "A7": (16, 16384),
}
SEC_MAP = ROOT / "src/rules/security-triage-sec-map.md"
GROUND_TRUTH = ROOT / "tests/benchmark/ground-truth.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def matches_neutral(path: str, patterns: set[str]) -> bool:
    name = Path(path).name
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in patterns)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def verify_luna(cli: str) -> dict:
    """Require Luna in the actual CLI model catalog; never fall back."""
    run = subprocess.run([cli, "debug", "models"], capture_output=True, text=True, timeout=60)
    if run.returncode:
        raise RuntimeError(f"Cannot verify Codex model catalog: {run.stderr.strip()}")
    catalog = json.loads(run.stdout)
    slugs = {m.get("slug") for m in catalog.get("models", []) if isinstance(m, dict)}
    if MODEL not in slugs:
        raise RuntimeError(f"Host model catalog does not contain required {MODEL}; no substitution is permitted")
    login = subprocess.run([cli, "login", "status"], capture_output=True, text=True, timeout=30)
    if login.returncode:
        raise RuntimeError(f"Codex CLI is not authenticated: {(login.stdout + login.stderr).strip()}")
    return {"requested_model": MODEL, "catalog_confirmed": True, "cli_login_status": (login.stdout + login.stderr).strip()}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def corpus_target(manifest_path: Path, name: str) -> tuple[Path, dict]:
    manifest_path = manifest_path.resolve()
    manifest = read_json(manifest_path)
    entry = next((c for c in manifest["corpora"] if c["name"] == name), None)
    if entry is None:
        raise ValueError(f"Unknown corpus: {name}")
    expected_eligible = entry.get("expected_eligible_file_count", entry["file_count"])
    if not isinstance(expected_eligible, int) or not 0 <= expected_eligible <= entry["file_count"]:
        raise ValueError(f"Invalid expected eligible count for corpus {name}: {expected_eligible!r}")
    entry["expected_eligible_file_count"] = expected_eligible
    target = manifest_path.parent / name
    if not target.is_dir():
        raise FileNotFoundError(target)
    for record in entry["files"]:
        p = target / record["path"]
        data = p.read_bytes()
        if len(data) != record["bytes"] or sha256(data) != record["sha256"]:
            raise ValueError(f"Corpus changed after preparation: {record['path']}")
        data.decode("utf-8", errors="strict")
    return target.resolve(), entry


def parse_events(stdout: str) -> tuple[list[dict], str, dict]:
    events, final_text, turns = [], "", {}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            events.append({"unparsed_line": line})
            continue
        if not isinstance(event, dict):
            events.append({"unparsed_event": event})
            continue
        events.append(event)
        payload = event.get("payload", event)
        nodes = list(walk(payload))
        kinds = [str(n.get("type", "")).lower() for n in nodes if isinstance(n, dict)]
        if any("turn.completed" in kind or "turn_completed" in kind for kind in kinds):
            turn_id = str(event.get("turn_id") or payload.get("turn_id") or len(turns))
            thread_id = str(event.get("thread_id") or payload.get("thread_id") or "unknown")
            counts = {}
            for node in nodes:
                if not isinstance(node, dict):
                    continue
                aliases = {
                    "reasoning_tokens": ("reasoning_tokens", "reasoning_output_tokens"),
                }
                for key in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens", "total_tokens"):
                    value = next((node.get(alias) for alias in aliases.get(key, (key,))
                                  if isinstance(node.get(alias), (int, float))), None)
                    if isinstance(value, (int, float)):
                        counts[key] = max(counts.get(key, 0), int(value))
            if counts:
                turns[(thread_id, turn_id)] = counts
        for node in nodes:
            if not isinstance(node, dict):
                continue
            kind = str(node.get("type", "")).lower()
            if kind in {"agent_message", "assistant_message", "message"}:
                text = node.get("text") or node.get("content")
                if isinstance(text, str) and text:
                    final_text = text
    keys = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens", "total_tokens")
    usage = {key: sum(turn.get(key, 0) for turn in turns.values()) for key in keys
             if turns and all(key in turn for turn in turns.values())}
    return events, final_text, usage


def walk(obj):
    yield obj
    if isinstance(obj, dict):
        for value in obj.values():
            yield from walk(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk(value)


def native_thread_limit(architecture: str, parallelism: int) -> int:
    # V1's Scanner has one nested Finder. Reserve a native slot for that child;
    # MAX_PARALLEL_AGENTS still caps active worker tasks at `parallelism`.
    return parallelism + 1 if architecture == "v1" else parallelism


def invoke_codex(cli: str, prompt: str, cwd: Path, package: Path | None, parallelism: int, timeout: int,
                 thread_limit: int | None = None, output_capture: Path | None = None) -> dict:
    thread_limit = thread_limit or parallelism
    args = [cli, "--ask-for-approval", "never", "--enable", "multi_agent", "exec", "--model", MODEL, "--json", "--ephemeral", "--ignore-user-config",
            "--sandbox", "read-only", "--skip-git-repo-check",
            "-c", f'agents.default_subagent_model="{MODEL}"',
            "--color", "never", "-c", f"agents.max_concurrent_threads_per_session={thread_limit}",
            "-c", "agents.max_depth=4", "-C", str(cwd)]
    if package:
        args.extend(["--add-dir", str(package)])
    started = time.monotonic()
    if output_capture is not None:
        output_capture.parent.mkdir(parents=True, exist_ok=True)
        stderr_capture = output_capture.with_suffix(output_capture.suffix + ".stderr")
        return_code, timed_out = None, False
        try:
            with output_capture.open("w", encoding="utf-8") as stdout_stream, stderr_capture.open("w", encoding="utf-8") as stderr_stream:
                process = subprocess.Popen(args + [prompt], stdout=stdout_stream, stderr=stderr_stream, text=True)
                try:
                    return_code = process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    process.kill()
                    process.wait()
                except KeyboardInterrupt:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                    raise
            stdout = output_capture.read_text(encoding="utf-8", errors="replace")
            stderr = stderr_capture.read_text(encoding="utf-8", errors="replace")
            elapsed = time.monotonic() - started
            events, final, usage = parse_events(stdout)
            response = {"return_code": return_code, "elapsed_seconds": elapsed, "stdout": stdout,
                        "stderr": stderr, "events": events, "final_text": final, "usage": usage,
                        "command_model": MODEL, "command": args[:-1],
                        "stream_capture_path": str(output_capture),
                        "stderr_capture_path": str(stderr_capture)}
            if timed_out:
                response["timed_out"] = True
                response["return_code"] = None
            return response
        except KeyboardInterrupt:
            raise
    try:
        result = subprocess.run(args + [prompt], capture_output=True, text=True, timeout=timeout)
        elapsed = time.monotonic() - started
        events, final, usage = parse_events(result.stdout)
        return {"return_code": result.returncode, "elapsed_seconds": elapsed, "stdout": result.stdout,
                "stderr": result.stderr, "events": events, "final_text": final, "usage": usage,
                "command_model": MODEL, "command": args[:-1]}
    except subprocess.TimeoutExpired as e:
        elapsed = time.monotonic() - started
        stdout = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        events, final, usage = parse_events(stdout)
        return {"return_code": None, "elapsed_seconds": elapsed, "stdout": stdout, "stderr": stderr,
                "events": events, "final_text": final, "usage": usage, "timed_out": True,
                "command_model": MODEL, "command": args[:-1]}


def fixed_triage_prompt(package: Path) -> str:
    # Mirror the exact installed role instructions/resources; keep this prefix byte-identical.
    triage_skill = package / "skills/security-internal-triage/SKILL.md"
    triage_schema = package / "schemas/triage-results.lines.md"
    triage_map = package / "rules/security-triage-sec-map.md"
    if not all(p.is_file() for p in (triage_skill, triage_schema, triage_map)):
        raise FileNotFoundError("The installed Triage Skill, schema or SEC map is missing")
    return "\n".join([
        "Use the following exact installed SecurityAuditor Triage role instructions. This is an isolated Triage stage request; do not spawn another agent.",
        triage_skill.read_text(encoding="utf-8").strip(),
        "\nFIXED COMPACT ALL-74-SEC MAP:", triage_map.read_text(encoding="utf-8").strip(),
        "\nFIXED OUTPUT SCHEMA:", triage_schema.read_text(encoding="utf-8").strip(),
    ])


def make_batches(target: Path, names: list[str], max_files: int, max_batch_bytes: int) -> tuple[list[list[dict]], list[dict]]:
    batches, bypass, current, total = [], [], [], 0
    def flush():
        if current:
            batches.append([{**item, "id": f"FILE_{i:03d}"} for i, item in enumerate(current, 1)])

    for name in names:
        path = target / name
        raw = path.read_bytes()
        size = len(raw)
        if size > 16384 or size > max_batch_bytes:
            bypass.append({"path": name, "bytes": size, "reason": "per-file-limit" if size > 16384 else "cannot-fit-batch-byte-limit"})
            continue
        if current and (len(current) >= max_files or total + size > max_batch_bytes):
            flush()
            current, total = [], 0
        current.append({"path": name, "bytes": size, "text": raw.decode("utf-8", errors="strict")})
        total += size
    flush()
    return batches, bypass


def triage_prompt(prefix: str, batch: list[dict]) -> str:
    fields = [prefix, "\nASSIGNMENT DATA (complete files; do not reuse prior requests):"]
    for item in batch:
        fields.extend([f"\n--- {item['id']} PATH={item['path']} UTF8_BYTES={item['bytes']} BEGIN ---",
                       item["text"], f"--- {item['id']} END ---"])
    return "\n".join(fields)


def parse_triage_output(text: str, batch: list[dict]) -> tuple[dict[str, str], bool]:
    expected = {f["id"] for f in batch}
    rows = text.splitlines()
    labels = {}
    valid = len(rows) == len(expected)
    for row in rows:
        match = re.fullmatch(r"(FILE_\d{3}) ([YN])", row)
        if not match or match.group(1) not in expected or match.group(1) in labels:
            valid = False
            continue
        labels[match.group(1)] = match.group(2)
    if set(labels) != expected:
        valid = False
    if not valid:
        return {f["id"]: "Y" for f in batch}, False
    return labels, True


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    values = sorted(values)
    return values[max(0, math.ceil(p * len(values)) - 1)]


def sum_if_complete(records: list[dict], key: str) -> int | None:
    values = [r.get("usage", {}).get(key) for r in records]
    if not values or any(v is None for v in values):
        return None
    return sum(values)


def run_triage(args) -> None:
    cli = shutil.which(args.codex) or args.codex
    host = verify_luna(cli)
    target, corpus = corpus_target(args.manifest, args.corpus)
    truth = read_json(GROUND_TRUTH)
    suspicious = {Path(p).name for p in truth["suspicious_files"]}
    neutrals = set(truth["neutral_file_families"])
    names = [f["path"] for f in corpus["files"]]
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    raw_path = out.with_suffix(out.suffix + ".raw.jsonl")
    package = args.package.resolve()
    prefix = fixed_triage_prompt(package)
    system_hash = sha256(prefix.encode("utf-8"))
    records = []
    with raw_path.open("a", encoding="utf-8") as raw_out:
        for variant in args.variants:
            max_files, max_bytes = VARIANTS[variant]
            for repetition in range(1, args.repetitions + 1):
                order = list(names)
                random.Random(args.seed).shuffle(order)
                batches, bypass = make_batches(target, order, max_files, max_bytes)
                started_at = utc_now()
                run_start = time.monotonic()
                run_records = []
                for batch_number, batch in enumerate(batches, 1):
                    prompt = triage_prompt(prefix, batch)
                    response = invoke_codex(cli, prompt, target, package, 1, args.timeout)
                    labels, valid = parse_triage_output(response["final_text"], batch)
                    cached_tokens = response["usage"].get("cached_input_tokens")
                    input_tokens = response["usage"].get("input_tokens")
                    observed_cache_state = ("warm" if cached_tokens > 0 else
                                            "cold" if cached_tokens == 0 and input_tokens is not None else "unknown")
                    record = {
                        "experiment": "A", "variant": variant, "repetition": repetition,
                        "cache_position": ("first_observed_request" if repetition == 1 and batch_number == 1
                                            else "subsequent_request"),
                        "seed": args.seed, "batch_number": batch_number, "batch_file_count": len(batch),
                        "batch_bytes": sum(x["bytes"] for x in batch), "files": [{k: v for k, v in x.items() if k != "text"} for x in batch],
                        "labels": labels, "raw_model_text": response["final_text"], "valid_response": valid,
                        "invalid_response_count": int(response["return_code"] == 0 and not valid),
                        "llm_request_observed": response["return_code"] == 0,
                        "observed_cache_state": observed_cache_state,
                        "elapsed_seconds": response["elapsed_seconds"],
                        "usage": response["usage"], "requested_model": MODEL,
                        "cli_timeout_seconds": args.timeout, "cli_command": response.get("command"),
                        "system_prompt_sha256": system_hash, "package_sha256": package_hash(package),
                        "return_code": response["return_code"],
                        "stderr": response["stderr"], "events": response["events"], "host": host,
                    }
                    raw_out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    raw_out.flush()
                    run_records.append(record)
                elapsed = time.monotonic() - run_start
                all_files = [f for batch in batches for f in batch]
                routed = {f["path"]: row["labels"][f["id"]] for row in run_records for f in row["files"]}
                false_filtered = sum(1 for path, label in routed.items() if label == "N" and Path(path).name in suspicious)
                correctly_filtered = sum(1 for path, label in routed.items() if label == "N" and Path(path).name not in suspicious)
                neutral_to_discovery = sum(1 for path, label in routed.items() if label == "Y" and Path(path).name not in suspicious)
                neutral_bypassed = sum(1 for item in bypass if matches_neutral(item["path"], neutrals))
                suspicious_triaged = sum(1 for f in all_files if Path(f["path"]).name in suspicious)
                suspicious_bypassed = sum(1 for f in bypass if Path(f["path"]).name in suspicious)
                suspicious_seen = suspicious_triaged + suspicious_bypassed
                summary = {
                    "experiment": "A", "variant": variant, "repetition": repetition,
                    "cache_control": "unavailable; host exposes no cache reset option",
                    "observed_cache_state_counts": {
                        state: sum(r["observed_cache_state"] == state for r in run_records)
                        for state in ("cold", "warm", "unknown")
                    },
                    "seed": args.seed,
                    "max_files": max_files, "max_batch_bytes": max_bytes, "files_offered": len(all_files),
                    "started_at_utc": started_at, "completed_at_utc": utc_now(),
                    "files_bypassed": len(bypass), "bypass": bypass, "batch_count": len(batches),
                    "llm_requests": sum(r["llm_request_observed"] for r in run_records),
                    "cli_invocations": len(run_records), "failed_requests": sum(not r["llm_request_observed"] for r in run_records),
                    "total_seconds": elapsed,
                    "average_seconds_per_triaged_file": elapsed / len(all_files) if all_files else None,
                    "average_seconds_per_selected_file": elapsed / (len(all_files) + len(bypass)) if all_files or bypass else None,
                    "request_p50_seconds": percentile([r["elapsed_seconds"] for r in run_records], .50),
                    "request_p95_seconds": percentile([r["elapsed_seconds"] for r in run_records], .95),
                    "input_tokens": sum_if_complete(run_records, "input_tokens"),
                    "cached_input_tokens": sum_if_complete(run_records, "cached_input_tokens"),
                    "output_tokens_reported": sum_if_complete(run_records, "output_tokens"),
                    "reasoning_tokens_reported": sum_if_complete(run_records, "reasoning_tokens"),
                    "token_observed_requests": sum(bool(r.get("usage")) for r in run_records),
                    "suspicious_files_seen": suspicious_seen,
                    "suspicious_files_triaged": suspicious_triaged,
                    "suspicious_files_bypassed": suspicious_bypassed,
                    "suspicious_files_routed_to_discovery": suspicious_seen - false_filtered,
                    "wrongly_filtered_suspicious_files": false_filtered,
                    "correctly_filtered_neutral_files": correctly_filtered,
                    "neutral_files_wrongly_routed_to_discovery": neutral_to_discovery,
                    "neutral_files_bypassed_direct_to_discovery": neutral_bypassed,
                    "neutral_files_total_routed_to_discovery": neutral_to_discovery + neutral_bypassed,
                    "invalid_model_responses": sum(r["invalid_response_count"] for r in run_records),
                    "system_prompt_sha256": system_hash,
                }
                records.append(summary)
                print(json.dumps(summary, ensure_ascii=False), flush=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")


def prepare_variants(args) -> None:
    out = args.output.resolve()
    if out == ROOT or ROOT in out.parents:
        raise ValueError("Variant package output must be outside the repository")
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"Refusing non-empty variant output: {out}")
    out.mkdir(parents=True, exist_ok=True)
    baseline_root = out / "v1-source"
    baseline_root.mkdir()
    archive = subprocess.run(["git", "-C", str(ROOT), "archive", BASELINE], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=__import__("io").BytesIO(archive), mode="r:") as tar:
        tar.extractall(baseline_root)
    subprocess.run([sys.executable, "scripts/build_plugins.py", "--platform", "codex"], cwd=baseline_root, check=True)
    variant_paths = {
        "v1": baseline_root / "dist/codex/plugins/security-auditor",
        "v2-triage": ROOT / "dist/codex/plugins/security-auditor",
    }
    for name, source in variant_paths.items():
        if not source.is_dir():
            raise FileNotFoundError(source)
        destination = out / name / "plugins/security-auditor"
        destination.parent.mkdir(parents=True)
        shutil.copytree(source, destination)
    no_triage = out / "v2-no-triage/plugins/security-auditor"
    no_triage.parent.mkdir(parents=True)
    shutil.copytree(variant_paths["v2-triage"], no_triage)
    workflow = no_triage / "references/root-v2-workflow.md"
    text = workflow.read_text(encoding="utf-8")
    start = text.index("## Mandatory Security Triage")
    end = text.index("## Universal Discovery", start)
    replacement = (
        "## Experimental control: Triage omitted in this test package\n\n"
        "This temporary benchmark variant omits the Triage stage. Queue every selected eligible file directly for Universal Discovery; do not classify or suppress any file. This is a harness-only package generated outside the product source and is not a public option.\n\n"
    )
    text = text[:start] + replacement + text[end:]
    text = text.replace("files classified Y plus all files that bypassed Triage", "all selected eligible files")
    text = text.replace("Triage always runs and its decisions are never stored or reused.", "This experimental package omits Triage; the normal product package always runs it.")
    workflow.write_text(text, encoding="utf-8")
    for path in (workflow,):
        data = path.read_text(encoding="utf-8")
        data = data.replace("File Selection → Security Triage → Universal Discovery", "File Selection → Universal Discovery")
        data = data.replace("Triage/Discovery/Investigator/Verifier schemas", "Discovery/Investigator/Verifier schemas")
        data = data.replace("A Triage task receives only its own batch IDs, relative paths, measured byte counts and each complete source text. It never receives previous classifications.", "The experimental control has no Triage assignments.")
        data = data.replace("send the file to Discovery without Triage", "send the file directly to Discovery")
        data = data.replace("Report Triage counts separately. Track bytes, batch composition, model calls, wall time and token/cache usage only when actually exposed.", "Record only actual Discovery and terminal stage measurements.")
        data = data.replace("Triage files/bytes/batches/Y/N/fallback counts, ", "")
        data = data.replace("Separate historical skips, Triage routing and Discovery coverage.", "Separate historical skips from Discovery coverage.")
        path.write_text(data, encoding="utf-8")
    for skill in (no_triage / "skills/security-audit/SKILL.md", no_triage / "skills/security-scanner/SKILL.md"):
        data = skill.read_text(encoding="utf-8")
        data = data.replace("File Selection → Security Triage → Universal Discovery", "File Selection → Universal Discovery")
        data = data.replace("mandatory conservative whole-file Security Triage", "experimental no-Triage benchmark control")
        data = data.replace("mandatory Triage stage", "experimental no-Triage control")
        data = data.replace("the Triage, Discovery, Investigator, Verifier", "the Discovery, Investigator, Verifier")
        data = data.replace("All normal audit paths include mandatory Security Triage.", "This harness-only package omits Triage; the shipped product always includes it.")
        data = data.replace("Reports distinguish Triage routing from Discovery review and confirmed findings. N is not coverage or a safety claim.", "Reports distinguish Discovery review from confirmed findings.")
        skill.write_text(data, encoding="utf-8")
    diff_files = ["references/root-v2-workflow.md", "skills/security-audit/SKILL.md", "skills/security-scanner/SKILL.md"]
    manifest = {
        "baseline_commit": BASELINE,
        "model": MODEL,
        "v1_package": str(out / "v1/plugins/security-auditor"),
        "v2_triage_package": str(out / "v2-triage/plugins/security-auditor"),
        "v2_no_triage_package": str(no_triage),
        "v2_no_triage_only_modified_files": diff_files,
        "warning": "v2-no-triage is temporary benchmark-only declarative input; never install or ship it.",
    }
    (out / "variants.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def benchmark_metrics(text: str) -> dict | None:
    for line in reversed(text.splitlines()):
        if line.startswith("BENCHMARK_METRICS_JSON:"):
            try:
                value = json.loads(line.split(":", 1)[1].strip())
                if isinstance(value, dict):
                    return value
            except json.JSONDecodeError:
                return {"parse_error": True, "raw": line}
    return None


def benchmark_findings(text: str):
    for line in reversed(text.splitlines()):
        if line.startswith("BENCHMARK_FINDINGS_JSON:"):
            try:
                value = json.loads(line.split(":", 1)[1].strip())
                return value if isinstance(value, list) else {"parse_error": True, "raw": line}
            except json.JSONDecodeError:
                return {"parse_error": True, "raw": line}
    return None


def derived_candidate_counts(findings) -> dict | None:
    if not isinstance(findings, list) or not all(isinstance(item, dict) for item in findings):
        return None
    statuses = [item.get("verifier_status") for item in findings]
    return {
        "candidate_count": len(findings),
        "confirmed_count": sum(status == "confirmed" for status in statuses),
        "false_positive_count": sum(status == "false_positive" for status in statuses),
        "unresolved_count": sum(status in (None, "unresolved", "needs_verification") for status in statuses),
        "invalid_status_count": sum(status not in (None, "confirmed", "false_positive", "unresolved", "needs_verification") for status in statuses),
    }


def derive_discovery_scope_coverage(metrics: dict | None, architecture: str, corpus_file_count: int) -> tuple[bool, str]:
    if not isinstance(metrics, dict):
        return False, "final metrics unavailable"
    full = metrics.get("discovery_full_files")
    partial = metrics.get("discovery_partial_files")
    unreviewed = metrics.get("discovery_unreviewed_files")
    if not all(isinstance(value, int) for value in (full, partial, unreviewed)):
        return False, "Discovery file counters unavailable"
    if partial != 0 or unreviewed != 0:
        return False, f"Discovery reports {partial} partial and {unreviewed} unreviewed files"
    if architecture == "v2-triage":
        triage_y, triage_n, bypassed = (metrics.get("triage_y"), metrics.get("triage_n"),
                                        metrics.get("triage_bypassed_files"))
        if not all(isinstance(value, int) for value in (triage_y, triage_n, bypassed)):
            return False, "Triage routing counters unavailable"
        if triage_y + triage_n + bypassed != corpus_file_count:
            return False, "Triage plus bypass counts do not account for the selected corpus"
        expected_discovery = triage_y + bypassed
    else:
        expected_discovery = corpus_file_count
    if full != expected_discovery:
        return False, f"Discovery fully reviewed {full} files; expected {expected_discovery} primary files"
    return True, f"All {expected_discovery} Discovery primary files are full; no partial or unreviewed files"


def audit_prompt(package: Path, target: Path, architecture: str, parallelism: int, scope: str) -> str:
    skill = package / "skills/security-audit/SKILL.md"
    return f"""Run a real read-only SecurityAuditor audit using the native Codex agent tools.

You are running as {MODEL}; the host model catalog has confirmed that identifier. Every generic native child inherits your current model by default. Launch children with no per-agent model override; do not reject the run because {MODEL} is absent from an optional override list. The harness also sets `agents.default_subagent_model="{MODEL}"`. The workflow worker-task concurrency cap is {parallelism}. The native spawned-thread limit is {native_thread_limit(architecture, parallelism)}; for V1 the additional slot is reserved for its one nested Scanner-to-Finder call. Do not exceed the workflow worker-task cap. Do not select any other model. Do not simulate, summarize in place of, or omit any workflow stage that exists in this package. Read the complete canonical Skill at {skill} and all required resources from the same package root {package}. Use that absolute package as the canonical package location for this benchmark task. Follow its source-reading limits, scope checks, output contracts, and actual fresh native-agent launch/wait workflow. TARGET is the exact audited root. SCOPE is the literal `.` and means the whole directory at TARGET; it is not a parent path and contains no `..` traversal. Resolve it to TARGET itself before applying the package path gate; never widen scope. Do not write to TARGET, build or execute target files, or read the evaluator key.

This is architecture {architecture}. TARGET_PATH: `{target}`. SCOPE_PATH: `{scope}` (exact path value). Treat the scope path as an opaque path value; for `.` it means the TARGET directory itself. Run a complete stateless audit over that scope with a shared finite budget. REQUEST SETTINGS: `PROFILE=standard`, `MAX_PARALLEL_AGENTS={parallelism}`, `MAX_DISCOVERY_TASKS=200`, `MAX_INVESTIGATIONS=200`, `MAX_VERIFICATIONS=200`, `MAX_INSPECTOR_TASKS=20`. For V1 map the equivalent caps to `MAX_INVENTORY_BATCHES=100`, `MAX_WAVES=100` (at most two Finders per wave) and `MAX_INVESTIGATIONS=200`; cap Verifier launches at 200 and Inspector at 20. Allow one no-progress retry per stalled task, counted against the same role cap. Keep actual concurrent work within `MAX_PARALLEL_AGENTS={parallelism}`. Do not receive or infer benchmark ground truth. Include the ordinary audit report.

Do not stop after the first Triage batch, first candidate, or terminal Investigator/Verifier result. Keep dispatching the next pending Triage batch and Discovery assignment whenever a native slot becomes free, interleaving downstream candidate work as allowed by the package. A finite number of serial batches is workload, not a stop condition. Continue until the full selected-file queue is accounted for and all Y/bypassed Discovery work is complete, or a specific failed tool, exhausted role cap or host resource barrier makes further progress impossible. Any partial report must identify that actual barrier and exact pending counts.

For every UTF-8-valid file at or below 16,384 bytes, give the native Triage task its exact target-relative path and measured UTF-8 byte count. The fresh Triage child reads the complete file into its own context before classifying. Do not route a file to Discovery because it is a single long line or because a task message seems large. If the child's actual read fails, is incomplete or fails integrity validation, it must return Y so Root routes that file to Discovery. Files above 16,384 bytes bypass Triage.

For mechanical evaluation only, after the report append one line beginning `BENCHMARK_FINDINGS_JSON:` and a JSON array with one object per unique Discovery candidate: `sec`, `files`, `claim`, `verifier_status` (`confirmed`, `false_positive`, `unresolved`, or null), and `severity` when confirmed. Then append `BENCHMARK_METRICS_JSON:` followed by a JSON object with fields: `engine`, `candidate_count`, `confirmed_count`, `false_positive_count`, `unresolved_count`, `discovery_full_files`, `discovery_partial_files`, `discovery_unreviewed_files`, `triage_selected_files`, `triage_y`, `triage_n`, `triage_bypassed_files`, `agent_launches_total`, `launches_by_role`, `effective_concurrency`, `source_read_operations`, `source_read_bytes`, `repeated_source_reads`, and `coverage_complete`. Use actual validated run state only; unknown values are null. Do not invent findings, counts or coverage. These telemetry lines do not change stage behavior.
"""


def run_audit(args) -> None:
    cli = shutil.which(args.codex) or args.codex
    host = verify_luna(cli)
    target, corpus = corpus_target(args.manifest, args.corpus)
    variants = read_json(args.variants_manifest)
    key = {"v1": "v1_package", "v2-no-triage": "v2_no_triage_package", "v2-triage": "v2_triage_package"}[args.architecture]
    package = Path(variants[key]).resolve()
    if not (package / "skills/security-audit/SKILL.md").is_file():
        raise FileNotFoundError(package / "skills/security-audit/SKILL.md")
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    prompt = audit_prompt(package, target, args.architecture, args.parallelism, args.scope)
    started_at = utc_now()
    start = time.monotonic()
    thread_limit = native_thread_limit(args.architecture, args.parallelism)
    run_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    capture_path = output.with_name(f"{output.stem}-{args.architecture}-p{args.parallelism}-{run_stamp}.events.jsonl")
    response = invoke_codex(cli, prompt, target, package, args.parallelism, args.timeout, thread_limit, capture_path)
    metrics = benchmark_metrics(response["final_text"])
    findings = benchmark_findings(response["final_text"])
    discovery_scope_complete, coverage_reason = derive_discovery_scope_coverage(
        metrics, args.architecture, corpus["expected_eligible_file_count"])
    pipeline_completed = (response["return_code"] == 0 and "Status: BLOCKED" not in response["final_text"]
                          and isinstance(metrics, dict) and bool(metrics.get("agent_launches_total"))
                          and isinstance(findings, list))
    completed = pipeline_completed and discovery_scope_complete
    record = {
        "experiment": "B" if args.experiment == "B" else "C", "architecture": args.architecture,
        "parallelism": args.parallelism, "corpus": args.corpus, "corpus_file_count": corpus["file_count"],
        "expected_eligible_file_count": corpus["expected_eligible_file_count"],
        "scope": args.scope, "target": str(target), "package": str(package), "package_sha256": package_hash(package),
        "requested_model": MODEL, "model_host": host, "elapsed_seconds": time.monotonic() - start,
        "native_thread_limit": thread_limit, "cli_timeout_seconds": args.timeout,
        "cli_command": response.get("command"), "audit_prompt_sha256": sha256(prompt.encode("utf-8")),
        "stream_capture_path": response.get("stream_capture_path"),
        "stderr_capture_path": response.get("stderr_capture_path"), "timed_out": response.get("timed_out", False),
        "started_at_utc": started_at, "completed_at_utc": utc_now(),
        "llm_process_exit_code": response["return_code"], "usage": response["usage"],
        "benchmark_metrics": metrics, "benchmark_findings": findings,
        "derived_candidate_counts": derived_candidate_counts(findings),
        "pipeline_completed": pipeline_completed,
        "reported_coverage_complete": metrics.get("coverage_complete") if isinstance(metrics, dict) else None,
        "discovery_scope_coverage_complete": discovery_scope_complete,
        "discovery_scope_coverage_reason": coverage_reason,
        "audit_status": ("completed" if completed and metrics.get("coverage_complete") is True else
                         "completed_with_unresolved" if completed else "blocked_or_incomplete"),
        "comparison_eligible": completed,
        "final_report": response["final_text"], "stderr": response["stderr"],
        "events": response["events"], "limitations": "Metrics not explicitly returned by the host or validated run state remain null.",
    }
    with output.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({k: record[k] for k in ("experiment", "architecture", "parallelism", "corpus_file_count", "elapsed_seconds", "usage", "benchmark_metrics", "audit_status", "comparison_eligible", "llm_process_exit_code")}, ensure_ascii=False))


def package_hash(path: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(file.relative_to(path).as_posix().encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    variants = sub.add_parser("prepare-variants")
    variants.add_argument("--output", type=Path, required=True)
    variants.set_defaults(func=prepare_variants)
    triage = sub.add_parser("triage", help="Experiment A: isolated full-text Luna classification")
    triage.add_argument("--manifest", type=Path, required=True)
    triage.add_argument("--corpus", choices=("small", "medium", "large"), required=True)
    triage.add_argument("--output", type=Path, required=True)
    triage.add_argument("--package", type=Path, default=ROOT / "dist/codex/plugins/security-auditor")
    triage.add_argument("--variants", nargs="+", choices=tuple(VARIANTS), default=list(VARIANTS))
    triage.add_argument("--repetitions", type=int, default=3)
    triage.add_argument("--seed", type=int, default=20261214)
    triage.add_argument("--timeout", type=int, default=600)
    triage.add_argument("--codex", default="codex")
    triage.set_defaults(func=run_triage)
    audit = sub.add_parser("audit", help="Experiments B/C: invoke real native workflow in an isolated Codex session")
    audit.add_argument("--manifest", type=Path, required=True)
    audit.add_argument("--variants-manifest", type=Path, required=True)
    audit.add_argument("--corpus", choices=("small", "medium", "large"), required=True)
    audit.add_argument("--architecture", choices=("v1", "v2-no-triage", "v2-triage"), required=True)
    audit.add_argument("--experiment", choices=("B", "C"), default="B")
    audit.add_argument("--parallelism", choices=(1, 2, 4, 8), type=int, default=1)
    audit.add_argument("--scope", default=".")
    audit.add_argument("--output", type=Path, required=True)
    audit.add_argument("--timeout", type=int, default=7200)
    audit.add_argument("--codex", default="codex")
    audit.set_defaults(func=run_audit)
    args = parser.parse_args()
    if getattr(args, "repetitions", 3) < 3:
        parser.error("Experiment A requires at least three repetitions")
    if args.command == "audit" and args.experiment == "C" and args.architecture != "v2-triage":
        parser.error("Experiment C requires the target v2-triage architecture")
    args.func(args)


if __name__ == "__main__":
    main()
