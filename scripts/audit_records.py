#!/usr/bin/env python3
"""Persistent audit records and report generation. Never schedules model tasks."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUN_ROOT = ROOT / ".security-audit" / "runs"
DOMAINS = ("authentication", "injection", "xss", "files", "network",
           "configuration", "mobile", "ai", "privacy", "resilience")
PHASES = ("discovery", "investigation", "verification")
CHECK = re.compile(r"^SEC-(?:0(?:0[1-9]|[1-6][0-9]|7[0-4]))$")
SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,95}$")


def load(path):
    if path.stat().st_size > 131072:
        raise ValueError("Record exceeds 128 KiB")
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                     dir=path.parent, prefix=".partial-", delete=False) as stream:
        tmp = Path(stream.name)
        try:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    os.replace(tmp, path)


def head(repo):
    result = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                            capture_output=True, text=True, timeout=15, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def init(target, output=RUN_ROOT):
    target = Path(target).resolve()
    if not target.is_dir():
        raise ValueError("Target repository does not exist")
    run = Path(output).resolve() / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if run.exists():
        run = run.with_name(run.name + "-" + os.urandom(3).hex())
    run.mkdir(parents=True)
    save(run / "manifest.json", {"format": "native-agents-v2", "target": str(target),
                                "commit": head(target), "domains": DOMAINS})
    for phase in PHASES:
        (run / phase).mkdir()
    return run


def manifest(run, expected_repo=None):
    result = load(Path(run) / "manifest.json")
    if result.get("format") != "native-agents-v2":
        raise ValueError("Legacy 14638-task run cannot be resumed by native agents; create a new run")
    target = Path(result["target"]).resolve()
    if expected_repo is not None and target != Path(expected_repo).resolve():
        raise ValueError("Run target does not match --repo")
    if result.get("commit") and head(target) != result["commit"]:
        raise ValueError("Target HEAD changed; start a new run")
    return result


def safe_file(repo, name):
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("Invalid source file path")
    rel = Path(name)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("Path escapes target repository")
    path = (repo / rel).resolve()
    if not path.is_relative_to(repo) or not path.is_file() or (repo / rel).is_symlink():
        raise ValueError(f"Invalid source location: {name}")
    return name


def required_text(value, label, limit=3000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"Invalid {label}")
    return value.strip()


def check_ids(ids):
    if not isinstance(ids, list) or not ids or len(ids) > 15:
        raise ValueError("check_ids must have 1-15 values")
    if not all(isinstance(v, str) and CHECK.fullmatch(v) for v in ids):
        raise ValueError("Invalid SEC id")
    return sorted(set(ids))


def all_records(run, phase):
    return [load(p) for p in sorted((Path(run) / phase).glob("*.json"))]


def all_candidates(run):
    return {candidate["id"]: candidate
            for wave in all_records(run, "discovery")
            for candidate in wave["candidates"]}


def record(run, phase, name, data):
    m = manifest(run)
    repo = Path(m["target"])
    if phase not in PHASES or not SLUG.fullmatch(name):
        raise ValueError("Invalid phase or record id")
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object")
    if phase == "discovery":
        if data.get("category") not in DOMAINS:
            raise ValueError("Unknown security category")
        required_text(data.get("scope"), "scope", 500)
        if not isinstance(data.get("searched"), list) or not data["searched"] or len(data["searched"]) > 100:
            raise ValueError("searched must list 1-100 inspected files or directories")
        for item in data["searched"]:
            required_text(item, "searched item", 300)
        if not isinstance(data.get("limitations"), list) or len(data["limitations"]) > 30:
            raise ValueError("limitations must be an array")
        for item in data["limitations"]:
            required_text(item, "limitation", 500)
        if type(data.get("complete_for_scope")) is not bool:
            raise ValueError("complete_for_scope must be boolean")
        if not isinstance(data.get("candidates"), list) or len(data["candidates"]) > 12:
            raise ValueError("Finder wave must return no more than 12 candidates")
        for item in data["candidates"]:
            if not isinstance(item, dict):
                raise ValueError("Candidate must be an object")
            f = safe_file(repo, item.get("file"))
            symbol = required_text(item.get("symbol"), "symbol", 300)
            required_text(item.get("reason"), "reason")
            item["check_ids"] = check_ids(item.get("check_ids"))
            if type(item.get("line")) is not int or item["line"] < 1:
                raise ValueError("Candidate requires a positive line number")
            key = data["category"] + ":" + f + ":" + symbol + ":" + ",".join(item["check_ids"])
            item["id"] = "C-" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
    else:
        candidate = data.get("candidate_id")
        if candidate not in all_candidates(run):
            raise ValueError("Candidate missing from discovery")
        evidence = data.get("evidence")
        if not isinstance(evidence, list) or len(evidence) > 20:
            raise ValueError("evidence must be an array (max 20)")
        for fact in evidence:
            if not isinstance(fact, dict):
                raise ValueError("Invalid evidence")
            safe_file(repo, fact.get("file"))
            if type(fact.get("line")) is not int or fact["line"] < 1:
                raise ValueError("Invalid evidence line")
            required_text(fact.get("reason"), "evidence reason")
        if phase == "investigation":
            if data.get("status") not in ("suspected", "not_issue", "needs_context"):
                raise ValueError("Unknown investigation status")
            required_text(data.get("trace"), "execution trace", 6000)
            if data["status"] == "suspected" and not evidence:
                raise ValueError("Suspected vulnerability needs evidence")
            if not isinstance(data.get("requested_files"), list) or len(data["requested_files"]) > 8:
                raise ValueError("Invalid requested_files")
            for f in data["requested_files"]:
                safe_file(repo, f)
        else:
            if candidate not in {v["candidate_id"] for v in all_records(run, "investigation")}:
                raise ValueError("Verify requires prior investigation")
            if data.get("status") not in ("confirmed", "false_positive", "needs_verification"):
                raise ValueError("Unknown verification status")
            if data.get("severity") not in ("critical", "high", "medium", "low", "none"):
                raise ValueError("Unknown severity")
            required_text(data.get("reason"), "verification reason", 6000)
            if data["status"] == "confirmed" and not evidence:
                raise ValueError("Confirmed finding needs evidence")
    dest = Path(run) / phase / (name + ".json")
    if dest.exists() and load(dest) != data:
        raise ValueError("Record already exists with different data; pick a new id")
    save(dest, data)
    return dest


def report(run):
    m = manifest(run)
    discovered = all_records(run, "discovery")
    cands = all_candidates(run)
    investigations = {v["candidate_id"]: v for v in all_records(run, "investigation")}
    verifications = {v["candidate_id"]: v for v in all_records(run, "verification")}
    lines = ["# SecurityAuditor native-agent report", "",
             "Target: " + m["target"], "Commit: " + str(m["commit"]), "",
             f"Discovery waves: {len(discovered)}; candidates: {len(cands)}; "
             f"investigations: {len(investigations)}; verifications: {len(verifications)}", "",
             "## Domain coverage (bounded, not a security pass)", "",
             "| Category | Discovery waves | State |", "|---|---:|---|"]
    for domain in DOMAINS:
        count = sum(w["category"] == domain for w in discovered)
        lines.append(f"| {domain} | {count} | {'partial' if count else 'not_started'} |")
    lines += ["", "## Findings", ""]
    severity = {"critical": 0, "high": 1, "medium": 2, "low": 3, "none": 4}
    ordered = sorted([(cid, v) for cid, v in verifications.items() if v["status"] != "false_positive"],
                     key=lambda pair: (pair[1]["status"] != "confirmed",
                                       severity[pair[1]["severity"]], pair[0]))
    for cid, v in ordered:
        c = cands[cid]
        lines += [f"### {cid}: {c['symbol']}",
                  f"- Checks: {', '.join(c['check_ids'])}",
                  f"- Location: {c['file']}:{c['line']}",
                  f"- Verdict: {v['status']} / {v['severity']}",
                  "- Evidence: " + v["reason"], ""]
    if not ordered:
        lines.append("No verified findings recorded.")
    missing = sorted(set(cands) - set(investigations))
    unverified = sorted(cid for cid, inv in investigations.items()
                        if inv["status"] == "suspected" and cid not in verifications)
    lines += ["", "## Outstanding work", "",
              f"Not investigated: {len(missing)} (" + ", ".join(missing[:20]) + ")",
              f"Suspected but unverified: {len(unverified)} (" + ", ".join(unverified[:20]) + ")",
              "All 74 SEC rules remain not-assessed outside the explicitly recorded discovery scopes.", ""]
    for wave in discovered:
        if not wave["complete_for_scope"]:
            lines.append(f"- Unfinished discovery: {wave['category']} / {wave['scope']}")
        for limitation in wave["limitations"]:
            lines.append(f"- {wave['category']} / {wave['scope']}: {limitation}")
    lines += ["", "No candidate is not proof of safety. No check is automatically marked passed or N/A."]
    path = Path(run) / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main():
    p = argparse.ArgumentParser(description="Result storage for native Codex security agents")
    commands = p.add_subparsers(dest="action", required=True)
    i = commands.add_parser("init")
    i.add_argument("--repo", type=Path, required=True)
    i.add_argument("--out", type=Path, default=RUN_ROOT)
    r = commands.add_parser("record")
    r.add_argument("--run", type=Path, required=True)
    r.add_argument("--phase", choices=PHASES, required=True)
    r.add_argument("--id", required=True)
    r.add_argument("--input", type=Path, required=True)
    for action in ("report", "status"):
        q = commands.add_parser(action)
        q.add_argument("--run", type=Path, required=True)
    a = p.parse_args()
    try:
        if a.action == "init":
            print(init(a.repo, a.out))
        elif a.action == "record":
            print(record(a.run, a.phase, a.id, load(a.input)))
        else:
            path = report(a.run)
            print(path)
            if a.action == "status":
                print(path.read_text(encoding="utf-8")[:2000])
    except (OSError, ValueError, json.JSONDecodeError, subprocess.TimeoutExpired) as exc:
        p.exit(2, f"SecurityAuditor: {exc}\n")


if __name__ == "__main__":
    main()
