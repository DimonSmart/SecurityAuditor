# SecurityAuditor

**Find vulnerabilities in large codebases with specialized AI agents.**

SecurityAuditor is a declarative security scanner for Codex and Claude Code. Instead of asking one AI agent to inspect an entire repository, it prioritizes potentially risky files, distributes bounded scanning tasks among specialized agents, and independently verifies suspected vulnerabilities against source evidence.

No custom scanning runtime. No MCP server. No modifications to the audited project.

## Why SecurityAuditor?

- **74 security checks:** authentication, authorization, injection, XSS, files, networking, configuration, mobile, AI, privacy and resilience. [Checklist and CWE mapping](src/rules/security-code-audit-checklist.md) ([SEC to CWE](src/rules/sec-to-cwe.md)).
- **Risk-based prioritization:** inspect higher-signal files first without excluding eligible zero-score files.
- **Attack surface discovery:** identify entry points, trust boundaries and unknown controls.
- **Bounded native agents:** fresh specialized contexts, compact source references and continuation of large tasks within available budgets.
- **Independent verification:** a suspicious code pattern is a candidate, not a confirmed vulnerability.
- **Optional incremental scanning:** reuse previously completed file-level checks when appropriate.

## Experimental Declarative V2

Use `MODE=fast` to try wide multi-file Discovery, integrated observations and direct independent candidate verification. The default remains V1 full. The new mode reduces the theoretical amount of repeated analysis; speed and quality claims require real comparative runs. See [fast usage](docs/usage.md#experimental-fast-mode) and [evaluation](docs/declarative-v2-evaluation.md).

![Flat experimental pipeline](docs/images/declarative-v2.svg)

## How V1 works

![Root coordinates the priority pass, Inventory, Scheduler and File Scanner with specialized native agents](docs/images/architecture-overview.svg)

The full audit starts with a mechanical risk-based file ordering (tests excluded by default) and an attempt to map the attack surface. Root asks Scheduler once per selected file for a complete ordered SEC plan, then executes its groups sequentially. File Scanner divides the work into bounded source ranges and delegates the candidate lifecycle to fresh agents.

![Finder discovers candidates, Investigator checks evidence, independent Verifier confirms or refutes](docs/images/evidence-verification.svg)

Only independently verified, source-supported findings count as confirmed vulnerabilities. Incomplete work remains visible, and the scanner continues other useful tasks when a local stage fails. The target stays read-only throughout.

[Explore the architecture, data flow and intermediate storage](docs/architecture.md).

## Install

Build from a checkout (Python 3.10+; PowerShell 7 optional):

```sh
python scripts/build_plugins.py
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

V1 full audits require native generic nested agents (two child levels). Claude Code requires fork mode disabled and sufficient spawn depth. Restart the host after installation. See [installation and host settings](docs/installation.md) for exact configuration, published marketplaces, local installer and smoke validation.

## Quick start

Open an authorized project. Run in Codex:

```text
$security-scanner
$security-scanner TARGET="/path/to/project" SCOPE=src
$security-scanner MODE=full GOAL=count COUNT=3
```

Or in Claude Code:

```text
/security-auditor:security-scanner
/security-auditor:security-scanner MODE=full GOAL=count COUNT=3
```

Use `MODE=fast PROFILE=standard` explicitly for the experimental pipeline. A bare invocation performs a stateless full audit of the current workspace. Use `MODE=smoke` to validate native delegation, `MODE=discovery` for unverified candidates, or `GOAL=type` / `GOAL=hypothesis` for focused review. `SCAN_MODE=FullScan` resets history; `SCAN_MODE=IncrementalScan` reuses it.

**IncrementalScan does not check whether source or dependencies changed.** Use FullScan when previous results are no longer reliable. [All options and limits](docs/usage.md).

## What the report looks like

Illustrative example, not results from an actual audit:

> **Security audit — partial coverage**
>
> Confirmed findings: 1 · Unverified candidates: 2
>
> **High — SQL injection (SEC-015)**  
> `src/Repository.cs:42-48`  
> Evidence: user-controlled input reaches a SQL query constructed without parameterization.  
> Impact: unauthorized query execution within the application's database permissions.  
> Remediation: use parameterized queries.
>
> Inventory: partial · Source checks: 128 complete, 12 partial  
> Stop reason: configured budget exhausted; remaining work is unexamined.

Actual reports separate Inventory and source-check completeness, accepted evidence, exclusions, history skips, unresolved work and stop reason. No findings does not prove a repository secure.

**Local reports may contain complete secret values. Do not share them as-is.** See [report handling](docs/usage.md#reports-and-safety).

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Codex, Claude Code, marketplace and host configuration |
| [Usage](docs/usage.md) | Modes, goals, budgets, incremental history and safety |
| [Architecture](docs/architecture.md) | Six diagrams: agents, priority queue, Inventory, scanning, evidence and storage |
| [Development](docs/development.md) | Packaging, CI, releases and native acceptance |
| [SEC checklist](src/rules/security-code-audit-checklist.md) | Canonical rules |
