#!/usr/bin/env python3
"""Native Codex audit launcher. Codex orchestrates subagents, not Python."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import audit_records

ROOT = Path(__file__).resolve().parents[1]


def arguments():
    p = argparse.ArgumentParser(description="SecurityAuditor native-agent mode")
    sub = p.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan")
    scan.add_argument("--repo", type=Path, required=True)
    scan.add_argument("--run", type=Path)
    scan.add_argument("--minutes", type=int, default=60)
    scan.add_argument("--mode", choices=("full", "discovery"), default="full")
    scan.add_argument("--model", default="gpt-oss")
    scan.add_argument("--provider", choices=("ollama", "cloud"), default="ollama")
    for action in ("report", "status"):
        q = sub.add_parser(action)
        q.add_argument("--run", type=Path, required=True)
    return p, p.parse_args()


def main():
    parser, args = arguments()
    if args.command in ("report", "status"):
        try:
            path = audit_records.report(args.run)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        print(path)
        if args.command == "status":
            print(path.read_text(encoding="utf-8")[:2000])
        return
    if not 1 <= args.minutes <= 1440:
        parser.error("--minutes must be between 1 and 1440")
    target = args.repo.resolve()
    if args.run:
        run = args.run.resolve()
        try:
            audit_records.manifest(run, target)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    else:
        try:
            run = audit_records.init(target)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    codex = shutil.which("codex")
    if not codex:
        parser.error("codex CLI not found on PATH; run codex --version")
    prompt = (
        "Use the $security-audit skill in this SecurityAuditor project. "
        f"MODE: {args.mode}. In discovery mode, only spawn Finder agents, record candidates, and report; DO NOT spawn investigators or verifiers. "
        "Follow the NATIVE-AGENT discovery -> investigation -> verification workflow. "
        "Spawn custom security_* finder subagents; dispatch focused investigations and independent verification. "
        "Use the lightweight audit_records.py helper to persist every completed discovery and finding. "
        "NEVER run the old grid-planning algorithm. "
        f"READ-ONLY TARGET: {target}. "
        f"OUTPUT RUN DIRECTORY: {run}. "
        f"TIME BUDGET: {args.minutes} minutes. "
        "All written files must be in the specified run directory. "
        "On resuming, inspect existing records before delegating and do not repeat completed work. "
        "Do not modify target source files. End with a report and list of unfinished coverage."
    )
    cmd = [codex, "exec"]
    if args.provider == "ollama":
        cmd += ["--oss", "--local-provider", "ollama", "-c", 'model_provider="ollama"']
    cmd += ["-c", "agents.enabled=true",
            "-c", "agents.max_concurrent_threads_per_session=2",
            "-m", args.model, "--sandbox", "workspace-write", "-"]
    print(f"Native security audit: {target}", flush=True)
    print(f"Run: {run}", flush=True)
    print(f"Mode: {args.mode}", flush=True)
    print(f"Model: {args.model} ({args.provider}); budget {args.minutes} minutes", flush=True)
    process = None
    try:
        process = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.PIPE, start_new_session=True)
        process.communicate(input=prompt.encode("utf-8"), timeout=args.minutes * 60)
        if process.returncode:
            print(f"Codex exited {process.returncode}; saved audit state: {run}", file=sys.stderr)
            raise SystemExit(process.returncode)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        print(f"Audit interrupted or timed out; resume with --run {run}", file=sys.stderr)
        raise SystemExit(124)
    finally:
        try:
            print(f"Report: {audit_records.report(run)}", flush=True)
        except (OSError, ValueError) as exc:
            print(f"Report error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
