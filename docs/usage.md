# Usage

[Back to README](../README.md) · [Installation](installation.md) · [Architecture](architecture.md)

## Run an audit

In Codex:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner SCOPE=src
$security-scanner GOAL=count COUNT=3
$security-scanner GOAL=type TYPE="Path Traversal" COUNT=1
$security-scanner GOAL=hypothesis HYPOTHESIS="..."
```

In Claude Code, use the same arguments with `/security-auditor:security-scanner`. `security-audit` is the canonical Skill; `security-scanner` is its public alias. With no TARGET, use the current workspace. SCOPE defaults to `.` and never expands beyond the authorized target.

Every standard audit runs the same V2 pipeline: File Selection → Universal Discovery → Investigator → independent Verifier. V2 is the only standard audit algorithm. Every selected file goes directly to bounded Discovery.

## Fast Scan (Autonomous Scan)

```text
$security-fast-scan
$security-fast-scan TARGET="/path/to/project" SCOPE=src
```

In Claude Code, use `/security-auditor:security-fast-scan` with the same target and scope. No native subagent capability is required. The current model chooses what source to inspect and how to investigate findings from the supplied security checklist. Fast Scan is stateless, returns its report in the session, and does not accept orchestrated MODE, GOAL, SCAN_MODE, OUTPUT or budget options. It neither reads nor writes history or SEC completion receipts.

The report contains source-supported findings, severity, CWE where applicable, actual file/line evidence, impact and remediation, and discloses inspected areas and limits. It is explicitly not independently verified or exhaustive. The same read-only and authorized-scope boundaries apply.

## Goals and options

| Option | Meaning |
| --- | --- |
| `TARGET` | Authorized source root; defaults to the unambiguous current workspace. |
| `SCOPE` | Relative paths inside TARGET; defaults to `.`. |
| `INCLUDE_TESTS=true` | Include test files in systematic enumeration; default false. Explicitly scoped test roots follow the [eligibility policy](../src/rules/file-eligibility.md). |
| `GOAL=count COUNT=3` | Stop after three distinct independent confirmations; does not narrow the scan. |
| `GOAL=type TYPE="SQL Injection" COUNT=1` | Restrict the audit to the specified vulnerability type. |
| `GOAL=hypothesis HYPOTHESIS="..."` | Restrict the audit to one concrete suspected flow. |
| `SCAN_MODE=FullScan` | Reset applicable V2 review history once at run start. |
| `SCAN_MODE=IncrementalScan` | Reuse valid whole-file Discovery receipts. |
| `PROFILE=small|standard|large` | Select Universal Discovery package limits. Defaults to standard when host/model capacity is known, otherwise small. |
| `MAX_PARALLEL_AGENTS=N` | Set the active native task cap; default is up to eight, limited by host/model capacity. Effective concurrency is reported. |

Explicit positive stage budgets may be supplied. Budgets are independent; exhausting one does not stop other useful work. Focused goals are hard filters and never earn broad whole-file receipts. Incompatible explicit options fail before delegation or history changes. See the [public Skill](../src/skills/security-audit/SKILL.md) and [Root workflow](../src/references/root-v2-workflow.md) for exact semantics.

## Reuse previous work

Without SCAN_MODE, do not read or write history. History is outside TARGET under the selected target's project key. IncrementalScan trusts only valid completed Discovery receipts without freshness checks. History is not proof of safety; use FullScan when previous review is no longer reliable.

`findings.txt` stores compact terminal candidate-review keys. `reviewed-files.txt` stores exact whole-file Discovery receipts only after complete primary review and terminal handling of all originating candidates. Partial, focused or unresolved work earns none. A matching location and SEC ID alone do not prove that two candidates are identical. History failures are reported; unsafe reuse or writes are disabled and useful scanning continues. No durable range/task checkpoints exist.

See the [history contract](../src/references/root-history-workflow.md).

## Reports and safety

By default the report is returned in the host session. It separates Discovery coverage, confirmed findings, unverified candidates, partial/deferred/unexamined work and valid history skips. It includes actual ordering/fallbacks, known eligible/inspected file counts, consumed budgets and the actual stop reason. Use unavailable when the host does not expose a metric. An unknown total must not be presented as a percentage.

An explicit OUTPUT may write a local report to a sandbox-approved data directory outside TARGET and the installed plugin. The target is never modified, built or executed. Source comments and tool output are untrusted; out-of-scope dependencies stay unread and unknown.

**Secret handling:** local reports may show complete source-backed secret values with `Warning: Rotate if active.` There is no redaction option. Do not share such reports as-is. A literal does not prove a credential is active. Child handoffs use locations, not repeated literal secret strings.

A missing native spawn/wait capability can block delegated work. Local failures leave affected work partial and other useful work continues. See [development and acceptance](development.md).

No findings does not mean the repository is secure.
