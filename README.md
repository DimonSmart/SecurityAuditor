# SecurityAuditor

**Find vulnerabilities with specialized AI agents or an autonomous security scan.**

SecurityAuditor is a declarative security auditor for Codex and Claude Code. Its standard orchestrated audit pipeline is File Selection → Universal Discovery → Investigator → independent Verifier. It uses native generic agents, keeps the audited target read-only and requires evidence before confirming a vulnerability. A separate Fast Scan Skill lets the current model choose its own targeted analysis strategy without mandatory native delegation.

No custom audit runtime. No MCP server. No modifications to the audited project.

## Why SecurityAuditor?

- **74 security checks:** authentication, authorization, injection, XSS, files, networking, configuration, mobile, AI, privacy and resilience. [Checklist and CWE mapping](src/rules/security-code-audit-checklist.md) ([SEC to CWE](src/rules/sec-to-cwe.md)).
- **Universal Discovery:** every selected file goes directly to bounded source analysis; related flows are considered together.
- **Independent verification:** a suspicious code pattern is a candidate, not a confirmed vulnerability.
- **Optional incremental scanning:** reuse only completed Discovery review receipts.

## Choose a scan strategy

- **Standard audit (V2):** bounded Universal Discovery, investigation, independent verification and coverage accounting.
- **Fast Scan (autonomous):** the current model directly searches for significant vulnerabilities using a self-contained checklist and evidence requirements. It is stateless, does not require subagents, and does not claim exhaustive coverage or independent verification. It also provides a baseline for evaluating the benefits of orchestration.

## Architecture

![V2 native pipeline from file selection through Universal Discovery, investigation and independent verification](docs/images/declarative-v2.svg)

The same fixed V2 pipeline runs for every standard audit. Selected files go directly to bounded Universal Discovery. The default concurrency is up to eight native agents when supported by the host. See the [architecture](docs/architecture.md) and [usage](docs/usage.md).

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
$security-fast-scan
$security-scanner TARGET="/path/to/project" SCOPE=src
$security-scanner GOAL=count COUNT=3
```

Or in Claude Code:

```text
/security-auditor:security-scanner
/security-auditor:security-fast-scan
/security-auditor:security-scanner GOAL=count COUNT=3
```

Use `security-fast-scan` for a separate, single-model targeted audit with optional TARGET and SCOPE. See [Fast Scan usage](docs/usage.md#fast-scan-autonomous-scan).

The default standard audit is stateless and uses the current workspace when TARGET is omitted. `SCAN_MODE=FullScan` resets review history; `SCAN_MODE=IncrementalScan` reuses valid Discovery receipts.

## Evaluation

The [V2 release acceptance](docs/declarative-v2-evaluation.md) records the final Luna audit and its honest partial-coverage result. The architecture decision and previous native comparison remain documented in the [historical benchmark report](docs/declarative-v2-integrated-triage-experiment.md); its measurements are evidence, not release thresholds or a performance guarantee.

No findings does not mean the repository is secure.
