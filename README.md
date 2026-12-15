# SecurityAuditor

**Find vulnerabilities with specialized AI agents or an autonomous security scan.**

SecurityAuditor is a declarative security scanner for Codex and Claude Code. Choose an orchestrated audit with risk-based file selection, specialized agents and independent verification, or Fast Scan, in which the current model chooses its own targeted analysis strategy.

No custom scanning runtime. No MCP server. No modifications to the audited project.

## Why SecurityAuditor?

- **74 security checks:** authentication, authorization, injection, XSS, files, networking, configuration, mobile, AI, privacy and resilience. [Checklist and CWE mapping](src/rules/security-code-audit-checklist.md) ([SEC to CWE](src/rules/sec-to-cwe.md)).
- **Risk-based prioritization:** inspect higher-signal files first without excluding eligible zero-score files.
- **Attack surface discovery:** identify entry points, trust boundaries and unknown controls.
- **Bounded native agents:** fresh specialized contexts, compact source references and continuation of large tasks within available budgets.
- **Independent verification:** a suspicious code pattern is a candidate, not a confirmed vulnerability.
- **Optional incremental scanning:** reuse previously completed file-level checks when appropriate.

## Choose a scan strategy

![Orchestrated Scan compared with Autonomous Scan](docs/images/scan-strategies.svg)

**Fast Scan (Autonomous Scan)** gives the current model a security checklist and evidence requirements, without a prescribed scanning algorithm. It targets significant findings quickly and does not require native subagents or produce exhaustive coverage or independent verification. It is also a baseline for measuring the value of orchestration.

**Orchestrated Scan** retains the existing bounded multi-agent workflow, coverage accounting and independent verification.

## How the orchestrated audit works

![Root coordinates the priority pass, Inventory, Scheduler and File Scanner with specialized native agents](docs/images/architecture-overview.svg)

The full audit starts with a mechanical risk-based file ordering (tests excluded by default) and an attempt to map the attack surface. Root asks Scheduler once per selected file for a complete ordered SEC plan, then executes its groups sequentially. File Scanner divides the work into bounded source ranges and delegates the candidate lifecycle to fresh agents.

![Finder discovers candidates, Investigator checks evidence, independent Verifier confirms or refutes](docs/images/evidence-verification.svg)

In full mode, only independently verified, source-supported findings count as confirmed vulnerabilities. Incomplete work remains visible, and the scanner continues other useful tasks when a local stage fails. The target stays read-only throughout.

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

Full audits require native generic nested agents (two child levels). Claude Code requires fork mode disabled and sufficient spawn depth. Restart the host after installation. See [installation and host settings](docs/installation.md) for exact configuration, published marketplaces, local installer and smoke validation.

## Quick start

Open an authorized project. Run in Codex:

```text
$security-scanner
$security-fast-scan
$security-scanner TARGET="/path/to/project" SCOPE=src
$security-scanner MODE=full GOAL=count COUNT=3
```

Or in Claude Code:

```text
/security-auditor:security-scanner
/security-auditor:security-fast-scan
/security-auditor:security-scanner MODE=full GOAL=count COUNT=3
```

A bare `security-scanner` invocation performs a stateless full audit of the current workspace. Use `security-fast-scan` for a separate, single-model targeted audit. Use `MODE=smoke` to validate native delegation, `MODE=discovery` for unverified candidates, or `GOAL=type` / `GOAL=hypothesis` for focused review. `SCAN_MODE=FullScan` resets history; `SCAN_MODE=IncrementalScan` reuses it.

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

Orchestrated reports separate Inventory and source-check completeness, accepted evidence, exclusions, history skips, unresolved work and stop reason. No findings does not prove a repository secure.

**Local reports may contain complete secret values. Do not share them as-is.** See [report handling](docs/usage.md#reports-and-safety).

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Codex, Claude Code, marketplace and host configuration |
| [Usage](docs/usage.md) | Modes, goals, budgets, incremental history and safety |
| [Architecture](docs/architecture.md) | Diagrams: scan strategies, agents, priority queue, Inventory, scanning, evidence and storage |
| [Development](docs/development.md) | Packaging, CI, releases and native acceptance |
| [SEC checklist](src/rules/security-code-audit-checklist.md) | Canonical rules |
