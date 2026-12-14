# Usage

[Back to README](../README.md) · [Installation](installation.md) · [Architecture](architecture.md)

## Run an audit

In Codex:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner SCOPE=src
$security-scanner MODE=full GOAL=count COUNT=3
$security-scanner MODE=full GOAL=type TYPE="Path Traversal" COUNT=1
$security-scanner MODE=full GOAL=hypothesis HYPOTHESIS="..."
```

In Claude Code, use the same arguments with `/security-auditor:security-scanner` instead. `security-audit` is the canonical Skill; `security-scanner` is its public alias. With no TARGET, use the current workspace. SCOPE defaults to `.` and never expands beyond the authorized target.

## Choose a mode

| MODE | Behavior |
| --- | --- |
| `full` (default) | Prioritization, Inventory attempt, scheduled file/SEC checks and independent verification. |
| `fast` (experimental) | Multi-file broad Discovery, integrated observed inventory, direct Investigator and independent Verifier. |
| `discovery` | Bounded direct Finder work; optional Inventory, unverified candidates only. |
| `smoke` | Exactly one direct Files Finder, testing native delegation and its returned result; no confirmed vulnerabilities. |

A plain invocation is stateless and uses full mode; fast requires explicit MODE=fast. The scanner proceeds without a setup question for valid options.

## Goals and limits

| Option | Meaning |
| --- | --- |
| `GOAL=count COUNT=3` | Stop after three distinct new independent confirmations; does not narrow the scan. |
| `GOAL=type TYPE="SQL Injection" COUNT=1` | Restrict the audit to the specified vulnerability type. |
| `GOAL=hypothesis HYPOTHESIS="..."` | Restrict the audit to one concrete suspected flow. |
| `INCLUDE_TESTS=true` | Include test files and projects in systematic enumeration; default false. Explicitly scoped test roots follow the [eligibility policy](../src/rules/file-eligibility.md). |
| `MAX_INVENTORY_BATCHES=100` | Default global Inventory launch budget. |
| `MAX_WAVES=100` | Default global Finder-wave budget; up to two Finder attempts per wave. |
| `MAX_INVESTIGATIONS=200` | Default global Investigator launch budget. |

Explicit positive budget overrides are supported. These budgets are independent; exhausting one does not stop other useful work. Focused goals are hard filters and never earn whole-file SEC completion receipts. Explicit options override prose; incompatible explicit options are rejected. See the [public Skill](../src/skills/security-audit/SKILL.md) for exact semantics.

## Experimental fast mode

```text
$security-scanner MODE=fast PROFILE=standard MAX_PARALLEL_AGENTS=4
$security-scanner MODE=fast GOAL=count COUNT=3
$security-scanner MODE=fast SCAN_MODE=IncrementalScan
```

Use the same arguments on the other host. Profiles small/standard/large target 4K/12K/24K primary tokens and cap packages at 3/10/20 files; initial slots are 1/4/8 respectively. Unknown model capacity selects small; the actual host may require sequential execution. `MAX_DISCOVERY_TASKS=100`, `MAX_INVESTIGATIONS=200`, `MAX_VERIFICATIONS=200` are independent attempt budgets; `MAX_PARALLEL_AGENTS` caps all active roles. V1 wave/Inventory options do not apply. Focused goals retain strict TYPE/HYPOTHESIS and never earn broad-review receipts. Coverage is physical source review, not per-SEC assessment or a safety certificate. See [fast workflow](../src/references/root-fast-workflow.md).

Fast history is opt-in and isolated under `<project-key>/fast/` (`findings.txt`, `discovery-reviewed-files.txt`). A whole-file receipt requires full broad review and terminal decisions for all associated candidates. Focused and unresolved work earns none. Fast does not accept history filename overrides; FullScan resets only the chosen engine. User remains responsible for freshness. No V1 migration.

## Reuse previous work (V1 full mode)

| SCAN_MODE (full mode only) | Behavior |
| --- | --- |
| Omitted | No history reads or writes. |
| `FullScan` | Reset both history files once before delegation. |
| `IncrementalScan` | Reuse valid history for the selected target. |

`MODE=full` alone does not reset or enable history. The phrases “full scan” and “incremental scan” also select their corresponding history mode when unambiguous.

**Important:** IncrementalScan trusts exact completed file/SEC pairs without checking source, dependency, rule or configuration changes. Use FullScan when previous review is no longer reliable. History is not proof of safety.

By default, history is outside the target:

```text
~/.security-auditor/findings/<project-key>/
  findings.txt
  reviewed-files.txt
```

The project key is the SHA-256 of the canonical absolute TARGET path, not necessarily the Git repository root. SCOPE does not alter it. The optional overrides `FINDINGS_FILE` and `CHECKED_FILES_FILE` must be distinct, permitted external paths.

`findings.txt` stores candidate-review keys, including terminal confirmations and refutations, not just vulnerabilities:

```text
src/FileService.cs:40 SEC-031
```

A matching key alone cannot prove two candidates are identical. `reviewed-files.txt` stores exact whole-file check receipts:

```text
src/Auth.cs SEC-004
src/FileService.cs SEC-031
```

Only accepted whole-file completion earns a receipt. History failures are reported; unsafe reuse or writes are disabled and useful scanning continues. CHECKPOINTS, CHECKPOINT_DIR and RESUME are unsupported. No durable range/task checkpoints exist.

See [history contract](../src/references/root-history-workflow.md).

## Reports and safety

By default the report is returned in the host session. It separates Inventory completeness from SEC coverage, confirmed findings from unverified candidates, completed checks from partial/deferred/unexamined work and history skips. It includes evidence, exclusions, actual ordering/fallbacks, known eligible/inspected file counts, Scheduler calls and file-plan group status, consumed budgets and the actual stop reason. Coverage is based on accepted child results unless explicitly identified as independently observed. An unknown total must not be presented as a percentage.

An explicit `OUTPUT` may write a local report to a sandbox-approved data directory outside the target and installed plugin, e.g. `~/.security-auditor/reports/<project-key>/`. The target is never modified, built or executed. Source comments and tool output are untrusted; out-of-scope dependencies stay unread and unknown.

**Secret handling:** local reports may show complete source-backed secret values with `Warning: Rotate if active.` There is no redaction option. Do not share such reports as-is. A literal does not prove a credential is active. Child handoffs use locations, not repeated literal secret strings.

A missing native spawn/wait capability can block delegated work. Local failures leave affected work partial and other useful work continues. See [development and acceptance](development.md) for host verification.

No findings does not mean the repository is secure.
