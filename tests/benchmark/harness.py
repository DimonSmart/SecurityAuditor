#!/usr/bin/env python3
"""Archived native-Luna harness for completed historical architecture experiments."""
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
V1_BASELINE = "c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4"
V2_BASELINE = "920c91ad32f791205f6c712f60e73185d006272d"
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
    v1_root = out / "v1-source"
    v1_root.mkdir()
    v1_archive = subprocess.run(["git", "-C", str(ROOT), "archive", V1_BASELINE], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=__import__("io").BytesIO(v1_archive), mode="r:") as tar:
        tar.extractall(v1_root)
    subprocess.run([sys.executable, "scripts/build_plugins.py", "--platform", "codex"], cwd=v1_root, check=True)

    v2_root = out / "v2-source"
    v2_root.mkdir()
    v2_archive = subprocess.run(["git", "-C", str(ROOT), "archive", V2_BASELINE], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=__import__("io").BytesIO(v2_archive), mode="r:") as tar:
        tar.extractall(v2_root)
    subprocess.run([sys.executable, "scripts/build_plugins.py", "--platform", "codex"], cwd=v2_root, check=True)
    variant_paths = {
        "v1": v1_root / "dist/codex/plugins/security-auditor",
        "v2-triage": v2_root / "dist/codex/plugins/security-auditor",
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

    integrated = out / "v2-integrated-triage/plugins/security-auditor"
    integrated.parent.mkdir(parents=True)
    shutil.copytree(variant_paths["v2-triage"], integrated)
    prepare_integrated_triage_package(integrated)
    diff_files = ["references/root-v2-workflow.md", "skills/security-audit/SKILL.md", "skills/security-scanner/SKILL.md"]
    integrated_files = [
        "references/root-v2-workflow.md", "references/root-guardrails.md",
        "references/file-priority.md", "skills/security-audit/SKILL.md", "skills/security-scanner/SKILL.md",
        "skills/security-internal-discovery/SKILL.md", "schemas/discovery-results.lines.md",
    ]
    manifest = {
        "baseline_commit": V2_BASELINE,
        "v1_reference_commit": V1_BASELINE,
        "model": MODEL,
        "v1_package": str(out / "v1/plugins/security-auditor"),
        "v2_triage_package": str(out / "v2-triage/plugins/security-auditor"),
        "v2_no_triage_package": str(no_triage),
        "v2_integrated_triage_package": str(integrated),
        "v2_no_triage_only_modified_files": diff_files,
        "v2_integrated_triage_only_modified_files": integrated_files,
        "warning": "v2-no-triage and v2-integrated-triage are temporary benchmark-only declarative inputs; never install or ship them.",
    }
    (out / "variants.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def prepare_integrated_triage_package(package: Path) -> None:
    """Create the isolated C prompt variant without changing canonical source."""
    def replace_once(path: str, old: str, new: str) -> None:
        target = package / path
        content = target.read_text(encoding="utf-8")
        if content.count(old) != 1:
            raise ValueError(f"Expected one integrated-triage edit point in {path}: {old[:90]!r}")
        target.write_text(content.replace(old, new), encoding="utf-8")

    replace_once(
        "skills/security-audit/SKILL.md",
        "SecurityAuditor's single standard V2 pipeline with mandatory conservative whole-file Security Triage and independent verification.",
        "SecurityAuditor V2 experiment package with conservative Triage integrated into Universal Discovery.",
    )
    replace_once(
        "skills/security-audit/SKILL.md",
        "Every standard audit uses one pipeline: **File Selection → Security Triage → Universal Discovery → Investigator → independent Verifier**.",
        "This temporary experiment package uses **File Selection → Universal Discovery with internal Triage → Investigator → independent Verifier**.",
    )
    replace_once(
        "skills/security-audit/SKILL.md",
        "Verify that the Triage, Discovery, Investigator, Verifier and optional Inspector Skills, SEC map and result schemas exist in this same installed package.",
        "Verify that the Discovery, Investigator, Verifier and optional Inspector Skills, integrated SEC map and result schemas exist in this same installed package. Do not launch the separate Triage Skill.",
    )
    replace_once(
        "skills/security-audit/SKILL.md",
        "All normal audit paths include mandatory Security Triage.",
        "This isolated benchmark package performs internal Triage within Universal Discovery; the shipped package remains unchanged.",
    )
    replace_once(
        "skills/security-scanner/SKILL.md",
        "The audit algorithm and mandatory Triage stage are fixed; there is no public MODE or TRIAGE option.",
        "This temporary benchmark package performs Triage inside Universal Discovery; there is no public MODE or TRIAGE option.",
    )

    workflow = """# Root — isolated V2 integrated-Triage experiment

Use only in this temporary benchmark package. The shipped workflow remains File Selection → separate Security Triage → Universal Discovery → Investigator → independent Verifier. This experiment's order is File Selection → Universal Discovery (short internal Triage followed immediately by Discovery Analysis) → Investigator → independent Verifier. No architecture selector is exposed by SecurityAuditor.

## Isolated reference precedence

This package changes Root and Discovery instructions only. Keep the shared `source-reading.md` and the Investigator/Verifier Skills and schemas identical to the V2 baseline. For Root and Discovery, the integrated workflow and Discovery-specific instructions below supersede separate-stage Triage passages in shared references. The integrated screen follows ordinary Discovery limits and adds no whole-file read exception.

## Initialize and select files

Before TARGET operations, read the installed `platform-delegation.md`, `root-guardrails.md`, `source-locations.md`, `source-reading.md`, `execution-profiles.md`, `file-priority.md`, Discovery/Investigator/Verifier schemas and exact installed Skills. Preserve TARGET, SCOPE, INCLUDE_TESTS and exact GOAL/TYPE/HYPOTHESIS. Keep reports/history outside TARGET and package. If SCAN_MODE is not active, do not access history. Track actual native launches, failures, retries and available measurements.

Apply the canonical file eligibility and deterministic priority pass once. Validate every page and the final enumeration. Freeze a unique selected-path set and count in stable order. Every selected path goes directly into a Universal Discovery primary package; there is no separate Triage launch or Root approval step. Use `references/execution-profiles.md` for normal Discovery limits. Do not cap a package at four files or 16 KiB total. Measure each file's size and validate UTF-8 after the path gate. If metadata or encoding is uncertain, keep the file assigned to Discovery and fail open to analysis.

## Universal Discovery with internal Triage

Assign bounded multi-file PRIMARY packages under the normal Discovery profile, up to its file, token, line, byte-per-response and source-operation limits. Keep all selected files in the queue and continue dispatching whenever a native slot is free. N files remain available as in-scope CONTEXT dependencies to every Discovery assignment.

Inside each fresh Discovery agent, perform a brief conservative Triage check while reading each PRIMARY file through the existing numbered Discovery protocol. For a completely readable file at or below 16,384 UTF-8 bytes, first use the content already read to decide whether any of the 74 canonical SEC checks could plausibly apply. If clearly neutral, record N and continue without awarding Discovery review. If suspicious, context-dependent or uncertain, immediately perform full Discovery analysis from that same in-context content. Do not reread any source interval because it passed Triage. For files over 16,384 bytes, or files that cannot be completely classified under the existing Discovery read limits, bypass the brief check and analyze them directly under the ordinary Discovery protocol. Any incomplete or uncertain classification fails open to full analysis. Do not launch a Triage child, make a second LLM classification call, return a preliminary Y/N to Root, or wait for permission to continue.

The short Triage screen uses `rules/security-triage-sec-map.md`, the canonical compact map of all 74 checks. It is routing only. A clearly neutral N is neither a complete security review nor a coverage receipt, and must remain usable as context. Candidates are source-backed hypotheses only. Preserve every candidate before crediting full Discovery analysis.

For each PRIMARY path, return one compact `TRIAGE path | Y`, `TRIAGE path | N`, or `TRIAGE path | BYPASS` line in the same completed Discovery result. Return ordinary `REVIEWED` intervals only for full Discovery analysis of Y or BYPASS files. Never emit an intermediate Triage-only result. A file's uncertain/incomplete Triage result is Y and remains pending until full Discovery analysis completes. Large-file BYPASS assignments use disjoint physical ranges and fresh continuation assignments as needed. No truncation or inferred EOF.

## Candidate review and completion

For every candidate, pass a bounded source-reference handoff, exact hypothesis and canonical SEC identity to a fresh Investigator. Investigator independently reads source and returns `suspected`, `not_issue` or `needs_context`; `not_issue` requires positive counterevidence against the full claim. A plausible suspicion goes to a fresh independent Verifier. Only supported `confirmed` or affirmative `false_positive` is terminal. Material unknowns stay unresolved. Use Inspector only for a specific missing evidence link.

Default caps are 200 Discovery launches, 200 Investigator launches, 200 Verifier launches and 20 Inspector launches. Internal Triage is part of Discovery and has no separate launch budget. Failed launches and one no-progress retry per stalled task count against their role cap. A local failure does not stop other useful work. Continue until every selected path has one integrated Triage outcome or an explicit error/defer state, every Y/BYPASS primary interval has full/partial/unreviewed Discovery accounting, and candidate work is terminal or truthfully unresolved, unless a concrete tool/resource barrier prevents progress.

Use history only for an explicitly active FullScan or IncrementalScan. Do not persist integrated Triage classifications or N as reviewed coverage. A Discovery receipt requires full primary coverage and terminal handling for originating candidates.

## Reporting

Report engine, TARGET/SCOPE, selected count, selection result, stop reason, effective concurrency, internal Triage Y/N/BYPASS counts, full/partial/unreviewed Discovery files and physical intervals when known, candidates, terminal outcomes, retries, failures, actual role launches, source reads/bytes and token/cache usage only when exposed. Separate routing completeness, full Discovery analysis and vulnerability confirmation. N is never security coverage. Do not fabricate unavailable metrics or performance claims.
"""
    (package / "references/root-v2-workflow.md").write_text(workflow, encoding="utf-8")

    discovery = package / "skills/security-internal-discovery/SKILL.md"
    content = discovery.read_text(encoding="utf-8")
    old = "Triage labels and prior classifications are not supplied and must not be inferred."
    new = "Perform the temporary integrated-Triage screen inside this Discovery context, from each file's already-read PRIMARY content, before full analysis. For this isolated Discovery role, these rules supersede separate-stage Triage passages in shared references; shared references remain byte-identical for Investigator and Verifier. Do not launch another agent or LLM call. N files remain context-readable and do not earn Discovery coverage."
    if content.count(old) != 1:
        raise ValueError("Expected one integrated-Triage edit point in Discovery Skill")
    content = content.replace(old, new)
    content = content.replace(
        "Load installed `references/root-guardrails.md`, `references/source-reading.md`, `rules/discovery-threat-map.md` and `schemas/discovery-results.lines.md` before reading TARGET.",
        "Load installed `references/root-guardrails.md`, `references/source-reading.md`, `rules/discovery-threat-map.md`, `rules/security-triage-sec-map.md` and `schemas/discovery-results.lines.md` before reading TARGET.",
    )
    content = content.replace(
        "Read numbered PRIMARY source in bounded slices, understanding each component once: entries, actor/input, trust boundaries, sensitive operations, effective controls and plausible unsafe flows. Consider all relevant threat classes together, not a separate pass per SEC.",
        "Read numbered PRIMARY source in bounded slices, understanding each component once: entries, actor/input, trust boundaries, sensitive operations, effective controls and plausible unsafe flows. For each completely readable PRIMARY file at or below 16,384 UTF-8 bytes, make a short conservative initial Triage decision from the content already read. If clearly neutral, mark N and continue without Discovery coverage. If suspicious, dependent on context, or uncertain, immediately analyze the same in-context content fully without rereading it. Files above the limit or not fully classifiable within the normal Discovery read limits bypass Triage and receive ordinary full analysis. Any uncertainty fails open to analysis. Use the fixed all-74-SEC compact map for this initial screen. Do not make a separate LLM call or delegate to another agent.",
    )
    (discovery).write_text(content, encoding="utf-8")

    schema = package / "schemas/discovery-results.lines.md"
    content = schema.read_text(encoding="utf-8")
    content = content.replace(
        "Output is plain UTF-8 lines, no fences. Example grammar (not evidence):",
        "Output is plain UTF-8 lines, no fences. In the integrated-Triage experiment, include exactly one final `TRIAGE <PRIMARY path> | Y|N|BYPASS` line per assigned PRIMARY file in the same result. Y and BYPASS remain pending until ordinary Discovery `REVIEWED` coverage is accepted; N never earns coverage. No preliminary result is returned to Root. Example grammar (not evidence):",
    )
    if "TRIAGE <PRIMARY path>" not in content:
        raise ValueError("Failed to add integrated-Triage result metadata")
    schema.write_text(content, encoding="utf-8")

    guardrails = package / "references/root-guardrails.md"
    content = guardrails.read_text(encoding="utf-8")
    content = content.replace(
        "Discovery reads the compact threat map and opens detailed rules only as needed. Triage uses only the fixed compact all-74-SEC map.",
        "Discovery reads the compact threat map and opens detailed rules only as needed. The isolated experiment's integrated screen uses the fixed compact all-74-SEC map inside Discovery.",
    )
    content = content.replace(
        "Each independent Triage task receives no prior classifications.",
        "The isolated experiment launches no Triage task; its short screen runs inside each Discovery task with no prior classifications.",
    )
    content = content.replace(
        "Triage is the whole-file exception: after joint batch packing, the fresh Triage child reads complete UTF-8 source for at most four files, each at most 16,384 bytes and no more than 16,384 bytes total, including a single long physical line. Standard task data contains only assigned IDs, paths, measured byte counts and validated TARGET/SCOPE; the child reads every file fully into its own context. A controlled isolated test may attach complete text directly. Verify EOF, strict decoding and exact byte counts; an incomplete or uncertain read routes that file to Discovery. Never truncate or classify a partial file.",
        "The isolated integrated-Triage screen adds no source-reading exception. Discovery performs its brief classification only from complete content already read within the normal profile; files above 16,384 bytes or beyond those read limits bypass the screen and receive ordinary Discovery analysis. Uncertainty routes to full analysis. Never classify partial content as N.",
    )
    content = content.replace(
        "- Triage is routing only. An exact N is permitted only for a clearly inert, complete file with no plausible concern under any of the 74 SEC checks. Uncertain, missing, duplicate, malformed or ambiguous output is Y. A Triage N is not a finding, coverage receipt or safety claim. It remains available as context to other agents. Never include a prior batch classification in another Triage task; never persist N as reviewed coverage.",
        "- In the isolated variant, the brief integrated screen is routing only. N is permitted only for a clearly inert, completely read file with no plausible concern under any of the 74 SEC checks. Uncertain or incomplete content is Y or BYPASS. N is not a finding, coverage receipt or safety claim, does not count as Discovery review, and remains available as context. Never persist N as reviewed coverage.",
    )
    guardrails.write_text(content, encoding="utf-8")

    priority = package / "references/file-priority.md"
    content = priority.read_text(encoding="utf-8")
    content = content.replace("before Triage and Discovery", "before Discovery")
    content = content.replace("through Triage, direct Discovery bypass or explicit error/defer state", "through Discovery assignment or explicit error/defer state")
    content = content.replace("stable order through Triage and Discovery", "stable order through Discovery")
    priority.write_text(content, encoding="utf-8")


def _benchmark_json(text: str, marker: str, expected_type):
    """Parse one JSON value after a benchmark marker, including next-line payloads."""
    offset = text.rfind(marker)
    if offset < 0:
        return None
    raw = text[offset + len(marker):].lstrip()
    try:
        value, _ = json.JSONDecoder().raw_decode(raw)
        if isinstance(value, expected_type):
            return value
    except json.JSONDecodeError:
        pass
    return {"parse_error": True, "raw": raw[:500]}


def benchmark_metrics(text: str) -> dict | None:
    return _benchmark_json(text, "BENCHMARK_METRICS_JSON:", dict)


def benchmark_findings(text: str):
    return _benchmark_json(text, "BENCHMARK_FINDINGS_JSON:", list)


def benchmark_path_ledger(text: str):
    return _benchmark_json(text, "BENCHMARK_PATH_LEDGER_JSON:", list)


def validate_path_ledger(ledger, corpus: dict, architecture: str) -> dict:
    """Reconcile Root's per-path states against the immutable corpus manifest."""
    if not isinstance(ledger, list) or not all(isinstance(row, dict) for row in ledger):
        return {"routing_complete": False, "discovery_analysis_complete": False,
                "reason": "per-path ledger is missing or malformed", "derived": None}
    expected = {record["path"] for record in corpus["files"]}
    actual_paths = [row.get("path") for row in ledger]
    duplicates = sorted({path for path in actual_paths if actual_paths.count(path) > 1 and isinstance(path, str)})
    actual = set(path for path in actual_paths if isinstance(path, str))
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    if duplicates or missing or extra or len(actual_paths) != len(expected):
        parts = []
        if missing:
            parts.append(f"{len(missing)} manifest paths missing")
        if extra:
            parts.append(f"{len(extra)} paths outside manifest")
        if duplicates:
            parts.append(f"{len(duplicates)} duplicate paths")
        if len(actual_paths) != len(expected) and not duplicates:
            parts.append(f"ledger has {len(actual_paths)} rows, expected {len(expected)}")
        return {"routing_complete": False, "discovery_analysis_complete": False,
                "reason": "; ".join(parts), "derived": None,
                "missing_paths": missing, "extra_paths": extra, "duplicate_paths": duplicates}

    by_path = {row["path"]: row for row in ledger}
    route_errors, analysis_errors = [], []
    triage_counts = {"Y": 0, "N": 0, "BYPASS": 0, "NOT_APPLICABLE": 0}
    full = partial = unreviewed = routed = 0
    no_triage = architecture == "v2-no-triage"
    for path in sorted(expected):
        row = by_path[path]
        triage = str(row.get("triage", "")).upper().replace("-", "_")
        discovery = str(row.get("discovery", "")).upper().replace("-", "_")
        if no_triage:
            if triage not in {"NOT_APPLICABLE", "NA", "N/A"}:
                route_errors.append(f"{path}: no-Triage run has triage={triage or 'missing'}")
            else:
                triage_counts["NOT_APPLICABLE"] += 1
            is_routed = True
        else:
            if triage not in {"Y", "N", "BYPASS"}:
                route_errors.append(f"{path}: invalid Triage state {triage or 'missing'}")
                is_routed = False
            else:
                triage_counts[triage] += 1
                is_routed = triage in {"Y", "BYPASS"}
            if triage == "N" and discovery not in {"NOT_PRIMARY", "CONTEXT_ONLY", "NOT_REVIEWED"}:
                route_errors.append(f"{path}: Triage N is not marked outside primary Discovery")
        if is_routed:
            routed += 1
            if discovery == "FULL":
                full += 1
            elif discovery == "PARTIAL":
                partial += 1
                analysis_errors.append(f"{path}: routed Discovery work is partial")
            elif discovery in {"UNREVIEWED", "NOT_REVIEWED", "PENDING", "ERROR"}:
                unreviewed += 1
                analysis_errors.append(f"{path}: routed Discovery work is {discovery.lower()}")
            else:
                analysis_errors.append(f"{path}: routed Discovery state is invalid ({discovery or 'missing'})")
        elif no_triage:
            if discovery != "FULL":
                analysis_errors.append(f"{path}: no-Triage primary Discovery state is {discovery or 'missing'}")
        elif triage == "N" and discovery not in {"NOT_PRIMARY", "CONTEXT_ONLY", "NOT_REVIEWED"}:
            analysis_errors.append(f"{path}: N file has invalid primary Discovery state {discovery}")

    if no_triage:
        routed = len(expected)
        expected_full = len(expected)
    else:
        expected_full = triage_counts["Y"] + triage_counts["BYPASS"]
    if full != expected_full:
        analysis_errors.append(f"per-path ledger has {full} full Discovery files, expected {expected_full}")
    derived = {
        "triage_selected_files": triage_counts["Y"] + triage_counts["N"],
        "triage_y": triage_counts["Y"],
        "triage_n": triage_counts["N"],
        # A has no Triage stage, so direct Discovery is not a Triage bypass.
        "triage_bypassed_files": 0 if no_triage else triage_counts["BYPASS"],
        "discovery_full_files": full,
        "discovery_partial_files": partial,
        "discovery_unreviewed_files": unreviewed,
        "selected_files": len(expected),
        "routed_discovery_files": routed,
        "triage_filtered_files": triage_counts["N"],
    }
    return {
        "routing_complete": not route_errors,
        "discovery_analysis_complete": not analysis_errors,
        "reason": "; ".join(route_errors + analysis_errors) if route_errors or analysis_errors else
                  "all manifest paths are unique and routed; every routed file has full Discovery analysis",
        "route_errors": route_errors,
        "analysis_errors": analysis_errors,
        "derived": derived,
    }


def validate_candidate_coverage(findings, ledger_rows, corpus: dict) -> dict:
    """Check that unresolved Discovery candidates do not receive FULL file receipts."""
    if not isinstance(findings, list) or not isinstance(ledger_rows, list):
        return {"consistent": False, "reason": "candidate list or path ledger unavailable",
                "candidate_count": None, "explicit_status_count": None,
                "unresolved_candidate_count": None, "unresolved_origin_paths": [],
                "full_receipt_conflicts": []}
    expected = {record["path"] for record in corpus["files"]}
    by_path = {row.get("path"): str(row.get("discovery", "")).upper().replace("-", "_")
               for row in ledger_rows if isinstance(row, dict)}
    origins, conflicts, errors = set(), set(), []
    explicit_status_count = 0
    unresolved_count = 0
    terminal = {"confirmed", "false_positive"}
    for index, finding in enumerate(findings):
        if not isinstance(finding, dict):
            errors.append(f"candidate {index + 1} is malformed")
            continue
        status = finding.get("verifier_status")
        if status is not None:
            explicit_status_count += 1
        if status in terminal:
            continue
        unresolved_count += 1
        files = finding.get("files")
        if isinstance(files, str):
            files = [files]
        if not isinstance(files, list) or not files:
            errors.append(f"candidate {index + 1} has no originating file paths")
            continue
        for path in files:
            if not isinstance(path, str) or path not in expected:
                errors.append(f"candidate {index + 1} has an invalid origin path: {path!r}")
                continue
            origins.add(path)
            if by_path.get(path) == "FULL":
                conflicts.add(path)
    if conflicts:
        errors.append(f"{len(conflicts)} unresolved-candidate origin files are incorrectly marked FULL")
    return {
        "consistent": not errors,
        "reason": "; ".join(errors) if errors else
                  "unresolved candidate origin files are not marked FULL",
        "candidate_count": len(findings),
        "explicit_status_count": explicit_status_count,
        "unresolved_candidate_count": unresolved_count,
        "unresolved_origin_paths": sorted(origins),
        "full_receipt_conflicts": sorted(conflicts),
    }


def compare_reported_path_metrics(metrics: dict | None, ledger_result: dict) -> list[str]:
    if not isinstance(metrics, dict) or not isinstance(ledger_result.get("derived"), dict):
        return ["reported counters unavailable for per-path reconciliation"]
    derived = ledger_result["derived"]
    mismatches = []
    for key in ("triage_selected_files", "triage_y", "triage_n", "triage_bypassed_files",
                "discovery_full_files", "discovery_partial_files", "discovery_unreviewed_files"):
        if metrics.get(key) != derived.get(key):
            mismatches.append(f"{key}: Root={metrics.get(key)!r}, path ledger={derived.get(key)!r}")
    roles = metrics.get("launches_by_role")
    total = metrics.get("agent_launches_total")
    if isinstance(roles, dict) and isinstance(total, int) and sum(v for v in roles.values() if isinstance(v, int)) != total:
        mismatches.append("agent_launches_total does not equal launches_by_role sum")
    return mismatches


def validate_selection_events(events: list[dict], corpus: dict, target: Path | None = None) -> dict:
    """Independently recover lexical selection pages from the saved CLI trace."""
    expected = {record["path"] for record in corpus["files"]}
    selected, extras = set(), set()
    target_root = target.resolve() if target is not None else None
    page_commands = 0
    for event in events:
        item = event.get("item") if isinstance(event, dict) else None
        if not isinstance(item, dict) or item.get("type") != "command_execution":
            continue
        command = item.get("command", "")
        # Prefer the bounded host-selection marker. Accept an unmarked `rg
        # --files` fallback only when the command actually inventories TARGET;
        # package skill-loading commands can mention rg in unrelated context.
        marked_selection = "SELECTION_OUTPUT=lexical" in command
        target_inventory = (
            re.search(r"\brg\s+--files\b", command)
            and (target_root is None or str(target_root) in command)
        )
        if not marked_selection and not target_inventory:
            continue
        page_commands += 1
        for line in str(item.get("aggregated_output") or "").splitlines():
            raw_path = line.strip().split("\t", 1)[0].strip()
            if raw_path in expected:
                selected.add(raw_path)
                continue
            path = Path(raw_path)
            if path.is_absolute():
                if target_root is not None:
                    try:
                        relative = path.resolve().relative_to(target_root).as_posix()
                    except (OSError, ValueError):
                        extras.add(raw_path)
                    else:
                        if relative in expected:
                            selected.add(relative)
                        else:
                            extras.add(relative)
                else:
                    extras.add(raw_path)
            elif raw_path and path.suffix and "/" not in raw_path and "\\" not in raw_path:
                extras.add(raw_path)
    if page_commands == 0:
        return {"available": False, "complete": None, "page_commands": 0,
                "selected_path_count": None, "missing_paths": [], "extra_paths": []}
    missing = sorted(expected - selected)
    extra = sorted(extras - expected)
    return {"available": True, "complete": not missing and not extra and len(selected) == len(expected),
            "page_commands": page_commands, "selected_path_count": len(selected),
            "missing_paths": missing, "extra_paths": extra}


def validate_manifest_inventory(target: Path, corpus: dict) -> dict:
    """Independently compare actual target files with the immutable manifest."""
    expected = {record["path"] for record in corpus["files"]}
    actual, symlinks = set(), []
    for path in target.rglob("*"):
        relative = path.relative_to(target).as_posix()
        if path.is_symlink():
            symlinks.append(relative)
        elif path.is_file():
            actual.add(relative)
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    return {
        "complete": not missing and not extra and not symlinks and len(actual) == len(expected),
        "manifest_file_count": len(expected), "actual_regular_file_count": len(actual),
        "missing_paths": missing, "extra_paths": extra, "symlink_paths": sorted(symlinks),
    }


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


def derive_discovery_scope_coverage(metrics: dict | None, architecture: str, corpus_file_count: int,
                                   path_ledger_validation: dict | None = None) -> tuple[bool, str]:
    if not isinstance(metrics, dict):
        return False, "final metrics unavailable"
    full = metrics.get("discovery_full_files")
    partial = metrics.get("discovery_partial_files")
    unreviewed = metrics.get("discovery_unreviewed_files")
    if not all(isinstance(value, int) for value in (full, partial, unreviewed)):
        return False, "Discovery file counters unavailable"
    if isinstance(path_ledger_validation, dict):
        derived = path_ledger_validation.get("derived") or {}
        routed = derived.get("routed_discovery_files")
        ledger_full = derived.get("discovery_full_files")
        ledger_partial = derived.get("discovery_partial_files")
        ledger_unreviewed = derived.get("discovery_unreviewed_files")
        if not all(isinstance(value, int) for value in (routed, ledger_full, ledger_partial, ledger_unreviewed)):
            return False, "Per-file ledger lacks Discovery analysis counts"
        if (path_ledger_validation.get("discovery_analysis_complete") is not True
                or ledger_full != routed or ledger_partial != 0 or ledger_unreviewed != 0):
            return False, path_ledger_validation.get("reason", "Per-file ledger shows incomplete Discovery analysis")
        if architecture in {"v2-triage", "v2-integrated-triage"}:
            triage_n = derived.get("triage_n", 0)
            return True, (f"All {routed} routed Discovery files are full; {triage_n} Triage N paths remain "
                          "outside Discovery and are not counted as reviewed")
        return True, f"All {routed} selected files have full Discovery analysis in the per-file ledger"
    if partial != 0 or unreviewed != 0:
        return False, f"Discovery reports {partial} partial and {unreviewed} unreviewed files"
    if architecture in {"v2-triage", "v2-integrated-triage"}:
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
    if architecture == "v2-triage":
        queue_instruction = "Do not stop after the first Triage batch, first candidate, or terminal Investigator/Verifier result. Keep dispatching the next pending Triage batch and Discovery assignment whenever a native slot becomes free, interleaving downstream candidate work as allowed by the package. A finite number of serial batches is workload, not a stop condition. Continue until the full selected-file queue is accounted for and all Y/bypassed Discovery work is complete, or a specific failed tool, exhausted role cap or host resource barrier makes further progress impossible. Any partial report must identify that actual barrier and exact pending counts."
        triage_input = "For every UTF-8-valid file at or below 16,384 bytes, give the native Triage task its exact target-relative path and measured UTF-8 byte count. The fresh Triage child reads the complete file into its own context before classifying. Do not route a file to Discovery because it is a single long line or because a task message seems large. If the child's actual read fails, is incomplete or fails integrity validation, it must return Y so Root routes that file to Discovery. Files above 16,384 bytes bypass Triage."
        triage_counts = "For `v2-triage`, report actual Triage file counts, Y/N/bypass counts and Discovery full/partial/unreviewed counts. For `v2-no-triage`, Triage does not exist: report zero for every Triage counter, including bypassed files, and use `NOT_APPLICABLE` for Triage in every path-ledger row. All selected paths are direct Discovery. For `v2-integrated-triage`, report per-file integrated Y/N/bypass states from completed Discovery results; count no separate Triage launches."
    elif architecture == "v2-integrated-triage":
        queue_instruction = "Do not stop after the first Discovery assignment, first candidate, or terminal Investigator/Verifier result. Keep dispatching the next pending Discovery assignment whenever a native slot becomes free, interleaving downstream candidate work as allowed by the package. Complete the selected-file routing and all Y/bypassed Discovery analysis, or identify a specific failed tool, exhausted role cap or host resource barrier and exact pending counts."
        triage_input = "Do not create a separate Triage task or model call. Follow the integrated-Triage instructions in the isolated Discovery Skill. For files the integrated screen cannot fully classify, bypass the screen and analyze under the ordinary Discovery protocol."
        triage_counts = "Report per-file internal Triage Y/N/bypass counts from completed Discovery results and zero separate Triage launches. N is not Discovery coverage."
    else:
        queue_instruction = "Do not stop after the first Discovery assignment, first candidate, or terminal Investigator/Verifier result. Keep dispatching the next pending Discovery assignment whenever a native slot becomes free, interleaving downstream candidate work as allowed by the package. Continue until the complete selected-file queue receives full Discovery analysis, or a specific failed tool, exhausted role cap or host resource barrier makes further progress impossible. Any partial report must identify that actual barrier and exact pending counts."
        triage_input = "This package has no Triage. Do not classify or suppress any selected file. Send every selected path directly to Discovery."
        triage_counts = "Triage does not exist in this architecture: report zero for every Triage counter, including bypassed files, and use `NOT_APPLICABLE` for Triage in every path-ledger row. All selected files are direct Discovery."
    return f"""Run a real read-only SecurityAuditor audit using the native Codex agent tools.

You are running as {MODEL}; the host model catalog has confirmed that identifier. Every generic native child inherits your current model by default. Launch children with no per-agent model override; do not reject the run because {MODEL} is absent from an optional override list. The harness also sets `agents.default_subagent_model="{MODEL}"`. The workflow worker-task concurrency cap is {parallelism}. The native spawned-thread limit is {native_thread_limit(architecture, parallelism)}; for V1 the additional slot is reserved for its one nested Scanner-to-Finder call. Do not exceed the workflow worker-task cap. Do not select any other model. Do not simulate, summarize in place of, or omit any workflow stage that exists in this package. Read the complete canonical Skill at {skill} and all required resources from the same package root {package}. Use that absolute package as the canonical package location for this benchmark task. Follow its source-reading limits, scope checks, output contracts, and actual fresh native-agent launch/wait workflow. TARGET is the exact audited root. SCOPE is the literal `.` and means the whole directory at TARGET; it is not a parent path and contains no `..` traversal. Resolve it to TARGET itself before applying the package path gate; never widen scope. Do not write to TARGET, build or execute target files, or read the evaluator key.

This is architecture {architecture}. TARGET_PATH: `{target}`. SCOPE_PATH: `{scope}` (exact path value). Treat the scope path as an opaque path value; for `.` it means the TARGET directory itself. Run a complete stateless audit over that scope with a shared finite budget. REQUEST SETTINGS: `PROFILE=standard`, `MAX_PARALLEL_AGENTS={parallelism}`, `MAX_DISCOVERY_TASKS=200`, `MAX_INVESTIGATIONS=200`, `MAX_VERIFICATIONS=200`, `MAX_INSPECTOR_TASKS=20`. For V1 map the equivalent caps to `MAX_INVENTORY_BATCHES=100`, `MAX_WAVES=100` (at most two Finders per wave) and `MAX_INVESTIGATIONS=200`; cap Verifier launches at 200 and Inspector at 20. Allow one no-progress retry per stalled task, counted against the same role cap. Keep actual concurrent work within `MAX_PARALLEL_AGENTS={parallelism}`. Do not receive or infer benchmark ground truth. Include the ordinary audit report.

For Discovery, use the actual `PROFILE=standard` limits from the installed `references/execution-profiles.md`: at most 10 PRIMARY files per package, 300 numbered physical lines per read, 32,768 UTF-8 bytes per source-bearing response, 20 total source read/search calls per fresh Discovery agent, and the 12,000/24,000 PRIMARY token target/maximum. These profile limits override the generic 100-line, 8 KiB and 10-call defaults for Discovery only. A complete physical line that fits the 32,768-byte response is readable; do not mark it unread because a smaller default limit applies. Investigator and Verifier retain their stricter role limits.

{queue_instruction}

{triage_input}

For mechanical evaluation only, after the ordinary report append `BENCHMARK_FINDINGS_JSON:` with one object per unique Discovery candidate: `sec`, `files`, `claim`, `verifier_status` (`confirmed`, `false_positive`, `unresolved`, or null), and `severity` when confirmed. Then append `BENCHMARK_METRICS_JSON:` with actual values for `engine`, `candidate_count`, `confirmed_count`, `false_positive_count`, `unresolved_count`, `discovery_full_files`, `discovery_partial_files`, `discovery_unreviewed_files`, `triage_selected_files`, `triage_y`, `triage_n`, `triage_bypassed_files`, `agent_launches_total`, `launches_by_role`, `agent_launch_failures`, `agent_retries`, `protocol_errors`, `effective_concurrency`, `source_read_operations`, `source_read_bytes`, `repeated_source_reads`, and `coverage_complete`. {triage_counts} Unknown values are null; output tokens include reasoning. Do not invent findings, counts or coverage. These telemetry lines do not change stage behavior.

Finally append `BENCHMARK_PATH_LEDGER_JSON:` and a JSON array with exactly one object per unique selected path. Each object has the exact target-relative `path`, `triage` (`Y`, `N`, `BYPASS`, or `NOT_APPLICABLE`) and `discovery` (`FULL`, `PARTIAL`, `NOT_REVIEWED`, or `NOT_PRIMARY`). For Triage N / internal N, use `NOT_PRIMARY` even when the file was read as context. This ledger is a post-run summary of validated Root state, not an instruction to change the audit. Do not include any unselected path or omit an unresolved selected path; use its actual incomplete status.
"""


def run_audit(args) -> None:
    cli = shutil.which(args.codex) or args.codex
    host = verify_luna(cli)
    target, corpus = corpus_target(args.manifest, args.corpus)
    variants = read_json(args.variants_manifest)
    key = {"v1": "v1_package", "v2-no-triage": "v2_no_triage_package", "v2-triage": "v2_triage_package",
           "v2-integrated-triage": "v2_integrated_triage_package"}[args.architecture]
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
    ledger = benchmark_path_ledger(response["final_text"])
    selection_events = validate_selection_events(response["events"], corpus, target)
    filesystem_inventory = validate_manifest_inventory(target, corpus)
    ledger_validation = validate_path_ledger(ledger, corpus, args.architecture)
    candidate_coverage = validate_candidate_coverage(findings, ledger, corpus)
    ledger_metric_errors = compare_reported_path_metrics(metrics, ledger_validation)
    discovery_scope_complete, coverage_reason = derive_discovery_scope_coverage(
        metrics, args.architecture, corpus["expected_eligible_file_count"], ledger_validation)
    source_analysis_complete = ledger_validation["discovery_analysis_complete"]
    discovery_analysis_complete = source_analysis_complete and candidate_coverage["consistent"]
    if not candidate_coverage["consistent"]:
        discovery_scope_complete = False
        coverage_reason += "; candidate coverage check failed: " + candidate_coverage["reason"]
    # The per-file ledger is authoritative for routing and work completion. Keep
    # discrepancies with aggregate counters visible without letting those
    # counters override the manifest-level reconciliation.
    routing_complete = ledger_validation["routing_complete"] and filesystem_inventory["complete"]
    routing_reason = ledger_validation.get("reason", "")
    if filesystem_inventory["complete"]:
        routing_reason += f"; independent target inventory and ledger match all {filesystem_inventory['manifest_file_count']} manifest paths"
    else:
        routing_reason += "; independent target inventory differs from manifest"
    if selection_events.get("available") and not selection_events.get("complete"):
        routing_reason += f"; saved CLI selection events contain only {selection_events.get('selected_path_count')} unique paths"
    elif not selection_events.get("available"):
        routing_reason += "; saved CLI selection events unavailable"
    pipeline_completed = (response["return_code"] == 0 and "Status: BLOCKED" not in response["final_text"]
                          and isinstance(metrics, dict) and bool(metrics.get("agent_launches_total"))
                          and isinstance(findings, list))
    completed = pipeline_completed and discovery_scope_complete and routing_complete and discovery_analysis_complete
    record = {
        "experiment": args.experiment, "architecture": args.architecture,
        "parallelism": args.parallelism, "corpus": args.corpus, "corpus_file_count": corpus["file_count"],
        "expected_eligible_file_count": corpus["expected_eligible_file_count"],
        "baseline_commit": V2_BASELINE,
        "corpus_manifest_sha256": sha256(args.manifest.resolve().read_bytes()),
        "corpus_file_manifest_sha256": sha256(json.dumps(corpus["files"], sort_keys=True).encode("utf-8")),
        "manifest_content_validation": {
            "complete": True, "validated_file_count": len(corpus["files"]),
            "manifest_sha256": sha256(args.manifest.resolve().read_bytes()),
            "file_manifest_sha256": sha256(json.dumps(corpus["files"], sort_keys=True).encode("utf-8")),
            "verification": "corpus_target checked every file's byte count, SHA-256 and UTF-8 before invocation",
        },
        "scope": args.scope, "target": str(target), "package": str(package), "package_sha256": package_hash(package),
        "requested_model": MODEL, "model_host": host, "elapsed_seconds": time.monotonic() - start,
        "native_thread_limit": thread_limit, "cli_timeout_seconds": args.timeout,
        "cli_command": response.get("command"), "audit_prompt_sha256": sha256(prompt.encode("utf-8")),
        "stream_capture_path": response.get("stream_capture_path"),
        "stderr_capture_path": response.get("stderr_capture_path"), "timed_out": response.get("timed_out", False),
        "started_at_utc": started_at, "completed_at_utc": utc_now(),
        "llm_process_exit_code": response["return_code"], "usage": response["usage"],
        "benchmark_metrics": metrics, "benchmark_findings": findings,
        "benchmark_path_ledger": ledger,
        "derived_candidate_counts": derived_candidate_counts(findings),
        "pipeline_completed": pipeline_completed,
        "reported_coverage_complete": metrics.get("coverage_complete") if isinstance(metrics, dict) else None,
        "discovery_scope_coverage_complete": discovery_scope_complete,
        "discovery_scope_coverage_reason": coverage_reason,
        "routing_complete": routing_complete,
        "routing_coverage_reason": routing_reason,
        "discovery_analysis_complete": discovery_analysis_complete,
        "source_analysis_complete": source_analysis_complete,
        "candidate_coverage_validation": candidate_coverage,
        "discovery_analysis_reason": ledger_validation.get("reason"),
        "path_ledger_validation": ledger_validation,
        "path_ledger_metric_errors": ledger_metric_errors,
        "selection_trace_validation": selection_events,
        "filesystem_inventory_validation": filesystem_inventory,
        "audit_status": ("completed_with_unresolved" if completed and
                         (derived_candidate_counts(findings) or {}).get("unresolved_count", 0) > 0 else
                         "completed" if completed else "blocked_or_incomplete"),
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
    audit.add_argument("--architecture", choices=("v1", "v2-no-triage", "v2-triage", "v2-integrated-triage"), required=True)
    audit.add_argument("--experiment", choices=("A", "B", "C"), default="B")
    audit.add_argument("--parallelism", choices=(1, 2, 4, 8), type=int, default=1)
    audit.add_argument("--scope", default=".")
    audit.add_argument("--output", type=Path, required=True)
    audit.add_argument("--timeout", type=int, default=7200)
    audit.add_argument("--codex", default="codex")
    audit.set_defaults(func=run_audit)
    args = parser.parse_args()
    if getattr(args, "repetitions", 3) < 3:
        parser.error("Experiment A requires at least three repetitions")
    args.func(args)


if __name__ == "__main__":
    main()
