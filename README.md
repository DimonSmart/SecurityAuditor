# SecurityAuditor

**Find vulnerabilities in large codebases with specialized AI agents.**

SecurityAuditor is a declarative security auditor for Codex and Claude Code. Its only standard audit pipeline is File Selection → mandatory Security Triage → Universal Discovery → Investigator → independent Verifier. It uses native generic agents, keeps the audited target read-only and requires evidence before confirming a vulnerability.

No custom audit runtime. No MCP server. No modifications to the audited project.

## Why SecurityAuditor?

- **74 security checks:** authentication, authorization, injection, XSS, files, networking, configuration, mobile, AI, privacy and resilience. [Checklist and CWE mapping](src/rules/security-code-audit-checklist.md) ([SEC to CWE](src/rules/sec-to-cwe.md)).
- **Conservative Triage:** complete small files are checked against all 74 risks; uncertain files go to Discovery.
- **Broad Discovery:** related source flows are considered together without repeating a separate first pass for each SEC.
- **Independent verification:** a suspicious code pattern is a candidate, not a confirmed vulnerability.
- **Optional incremental scanning:** reuse completed Discovery review receipts while rerunning Triage.

## Architecture

![V2 native pipeline from file selection through Triage, Discovery, investigation and independent verification](docs/images/declarative-v2.svg)

The same fixed pipeline runs for every standard audit. Triage is mandatory and has no user-facing toggle. It sees complete source for deterministic batches up to four files and 16 KiB UTF-8 total, with a 16 KiB per-file limit. Larger files go directly to Discovery. Triage N is not coverage, safety evidence or a persistent skip; those files remain available as context to later agents. See the [architecture](docs/architecture.md) and [usage](docs/usage.md).

## Install

Build from a checkout (Python 3.10+; PowerShell 7 optional):

```sh
python3 scripts/build_plugins.py
```

Register the generated marketplace using its absolute path.

**Codex**

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor/dist/codex
codex plugin add security-auditor@security-auditor-local
```

**Claude Code**

```text
claude plugin marketplace add /absolute/path/to/SecurityAuditor/dist/claude
claude plugin install security-auditor@security-auditor-local
```

See [installation and host settings](docs/installation.md).

## Quick start

Open an authorized project. Run in Codex:

```text
$security-scanner
$security-scanner TARGET="/path/to/project" SCOPE=src
$security-scanner GOAL=count COUNT=3
```

Or in Claude Code:

```text
/security-auditor:security-scanner
/security-auditor:security-scanner GOAL=count COUNT=3
```

The default audit is stateless and uses the current workspace when TARGET is omitted. `SCAN_MODE=FullScan` resets review history; `SCAN_MODE=IncrementalScan` reuses valid Discovery receipts while rerunning Triage.

## Evaluation

V2 speed and quality have not been established by the architecture alone. The real native-host comparison, Triage batch study, concurrency test and measured results are documented in the [benchmark protocol](tests/manual/declarative-v2.md) and [benchmark report](docs/declarative-v2-benchmark-results.md).

No findings does not mean the repository is secure.
