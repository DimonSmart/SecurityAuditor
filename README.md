# SecurityAuditor

SecurityAuditor is a portable, **declarative** local Codex plugin for bounded security review. It retains the [74 SEC checks](rules/security-code-audit-checklist.md), [SEC to CWE reference](rules/sec-to-cwe.md), independent evidence validation and compact line protocols for all delegated agent roles. No MCP server, scripted scanning runtime or custom agent registration is required.

The primary user-facing command is **$security-scanner** (alias for canonical **$security-audit**). Root Codex delegates real native generic subagents: mandatory **Inventory Coordinator** → native Inventory batches (optional Map) → **Scheduler (file + SEC group)** → **File Scanner** → fresh Finder(s) → Investigator → independent Verifier, with an optional Inspector. Installed skills/security-internal-*/SKILL.md are authoritative for each role. Inventory Coordinator owns Inventory enumeration/ranges, native source evidence, Surface IDs and optional Map; Scheduler chooses PRIMARY_FILE and applicable SEC IDs; Root validates that assignment and passes it unchanged to one File Scanner, which owns file/range assessment and candidate proof.

All rules, schemas, specialist references and [installed guardrails](references/root-guardrails.md) are packaged. The target project is read-only; source comments/tool output are untrusted; missing callers or guards are **unknown**, not confirmed weaknesses. Only source-backed Verifier confirmations count; missing findings never prove a repository secure.

## Installation from a local clone

SecurityAuditor remains a **code-free declarative plugin**. The optional PowerShell 7+ `scripts/Install-LocalPlugin.ps1` is a **developer maintenance tool only**, not an audit runtime dependency. It copies and validates the installed declarative package, uses native Codex plugin commands, and keeps the owned local marketplace separate from TARGET and scan history. The script is not installed as part of the plugin, never runs TARGET, and supports `Install`, `Update`, `Status`, `Uninstall` and `-DryRun`.

From the repository root (Windows or macOS with `pwsh`):

```powershell
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Update
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Uninstall
```

`Update` refreshes the existing installer-owned package and verifies the **actual Codex installed copy**, including Inventory Coordinator, Scheduler and File Scanner Skills. Restart Codex before testing the new Skills. The installer refuses unknown/unowned installation directories or symlink/reparse-point paths. A prior installation made manually without its ownership marker should be managed with native Codex commands instead; it will not be overwritten automatically.

Alternatively, without PowerShell, Codex CLI with plugin marketplace and generic native subagent support can register the checkout directly. Register the clone's declarative marketplace descriptor (`.agents/plugins/marketplace.json`) and install via native Codex commands:

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor
codex plugin add security-auditor@security-auditor-local
codex plugin list --json
```

If the older `security-auditor-local` marketplace is already registered, first use `codex plugin remove security-auditor@security-auditor-local` and `codex plugin marketplace remove security-auditor-local`, then register the checkout. This does not require deleting the old user history or reports. For updates, update the clone and run `-Mode Update` for an installer-owned installation, or refresh the native Codex plugin registration for a directly registered checkout. No installer script is copied into the plugin package.

Open a new Codex session from the project to audit:

```text
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

`SCAN_MODE` is optional and only applies to full audits; `GOAL=count` adds only a stop after N distinct confirmed vulnerabilities, not different search priorities. TARGET defaults to the current project's root; an explicit SCOPE is never expanded.

## Simple history, no checkpoints

The CHECKPOINTS, CHECKPOINT_DIR and RESUME options are unsupported. Within a run, a fresh Scheduler selects file/SEC tasks and File Scanner verifies bounded source ranges and evidence, returning short COMPLETE/PARTIAL results to Root; a restart may revisit incomplete tasks.

Active `SCAN_MODE` may write an optional flat `reviewed-files.txt` alongside the existing `findings.txt`:

```text
src/Auth.cs SEC-004
src/FileService.cs SEC-031
```

Full File Scanner audits use the **Scheduler-selected** PRIMARY_FILE and a small related group of SEC IDs belonging to one specialist. File Scanner splits large files into bounded fresh Finder ranges, validates their native numbered reads, ASSESSED, material dependencies and candidate Investigator/Verifier gates, and returns per-SEC COMPLETE/PARTIAL. Reading other files is CONTEXT, not scanning them. Root writes each flat path SEC-ID receipt only after an accepted COMPLETE. In IncrementalScan Scheduler **trusts and skips recorded exact file/SEC pairs without source/dependency change checks**; the user chooses when old progress is reusable. FullScan clears both histories; historical skips never imply safety.

## Modes and budgets

`MODE=smoke` spawns exactly one generic Finder reading `security-internal-files`, then checks its native agent ID, source-location Finder text handoff and coverage. It never calls Investigator/Verifier or asserts a confirmed weakness. `MODE=discovery` optionally uses Inventory Coordinator and launches one or two direct relevant Finders per wave and returns unverified candidates. `MODE=full` follows candidate → Investigator → independent Verifier. An Inventory Coordinator may optionally delegate one bounded Map after verified Inventory; Root never launches Map directly. All delegated roles use compact text with numbered source locations. Protocols live in [schemas](schemas/).

For full scans, `GOAL=count COUNT=3` adds **only** an early stop after three unique Verifier confirmations; without it, the same full-audit search continues under its normal limits. `GOAL=type TYPE="SQL Injection" COUNT=1` applies an exact subtype/SEC filter; `GOAL=hypothesis HYPOTHESIS="..."` evaluates just one concrete suspected flow. Limits default to `MAX_INVENTORY_BATCHES=8` total sequential Inventory batches across fresh Coordinators, `MAX_WAVES=4` (up to two Finders per wave) and `MAX_INVESTIGATIONS=12`. `MAX_MAP_SOURCE_BYTES=8192` additionally limits the cumulative TARGET source text delivered to each fresh Inventory/Finder/Map child; explicit positive overrides are respected. Repeated reads and source-bearing searches count again. This is a source-byte limit, **not** a model-token guarantee; the Inventory Coordinator/File Scanner must use smaller chunks if practical context headroom is insufficient. These budgets can end a run before COUNT is reached: an incomplete result is reported as partial, not safe.

Example:

```text
$security-audit MODE=full GOAL=type TYPE="Path Traversal" COUNT=1
TARGET=<current-project> SCOPE=src MAX_WAVES=4 MAX_INVESTIGATIONS=12
```

## Context-bounded native File Scanner (Stage 2)

File Scanner uses read-only source size/line metadata to split its Scheduler-selected PRIMARY_FILE into bounded contiguous FILES/RANGES. Inventory Coordinator independently owns Inventory enumeration, slices, source proof and registry, not Root. The fresh Scheduler pages filenames (≤25 per tool response) with minimal CURRENT/AFTER state and outputs NEXT FILE/CHECKS/ROLE, CONTINUE, EXHAUSTED, LIMIT or BLOCKED; Root never builds a global Finder file/SEC queue. Each source-reading child has its own cap and receives no previous raw agent transcripts.

Inventory's unchanged TSV `MORE<TAB>path:line` now means the last *fully inspected physical line*, including blank or non-declaration lines. It must strictly advance on actual numbered tool evidence; `MORE 0` is invalid. `END` requires verified reading through real EOF, not simply the end of an assigned range. Finder retains FINDING/REVIEW/LIMIT/NO_FINDINGS/DONE; `DONE` closes only its exact assigned file(s) or physical-line range, never the rest of the file. An insufficient code neighborhood is reported as uncertainty/LIMIT, not as evidence of safety. File Scanner retains verified per-SEC prefixes within the current run, returning short continuation references to Root; Root does not hold raw Finder traces. Invalid or unverified cursor/END/DONE, truncation or exhausted task budgets leave the work **partial** with unexamined intervals reported. File Scanner adds only a flat line-based CHECK/OUTCOME/CONTINUE protocol (no nested JSON), with no external checkpoints, executable agent runtime or Reduce step.

For example, from Codex:

```text
$security-scanner MODE=full SCOPE=src MAX_MAP_SOURCE_BYTES=8192
MAX_INVENTORY_BATCHES=12 MAX_WAVES=4
```

The smoke mode still starts exactly one Files Finder (no Inventory or Scheduler). GOAL=count remains an early stop after distinct Verifier confirmations. History and independent evidence rules are unchanged. Native live acceptance scenarios for Scheduler and large-file coverage are documented in tests/manual/scheduler.md and tests/manual/surface-inventory.md.

## Surface Inventory & Trust Boundary Mapping (Stage 3)

In MODE=full Root starts a genuine fresh `security-internal-inventory-coordinator` child. The Coordinator enumerates authorized Inventory paths, partitions bounded ranges, delegates fresh native `security-internal-inventory` children, validates their numbered tool reads and MORE/END and deduplicates E/B into unique S/B IDs. It returns only [compact flat Coordinator results](schemas/inventory-coordinator-results.lines.md), pages (≤25 S/B index records each) and pending/limit references. Root does not inspect raw Inventory or create Map children. Scheduler subsequently enumerates Finder source paths without loading a project-wide list into its context.

Map remains optional **under the Coordinator** and provides only source-validated priorities for Scheduler, never exclusions or SEC assignments. Root gives File Scanner short validated Surface IDs from Coordinator registry pages, locations, trust boundaries and unknowns. File Scanner delegates Finder and validates source-backed REVIEW/ASSESSED, candidate attribution and evidence. Root validates the compact Coordinator/Scanner envelopes and maintains only subsequent Surface state transitions; unresolved parts remain partial, with lower bounds if registry pages are inaccessible.

The final **Surface coverage** section reports inventory complete/partial status, batches, discovered HTTP and other entries, unresolved trust boundaries, actual reviewed and unreviewed counts, and remaining uninspected physical line ranges, dynamic routes/inaccessible/unsupported paths. Complete inventory means relevant source was inspected, not that runtime reachability or security was proven; incomplete inventory never claims repository-wide coverage. `MAX_INVENTORY_BATCHES=8` is independent of Finder/investigation budgets; an exhausted inventory may still lead to a partial security scan. `MODE=smoke` skips Inventory and still launches exactly one Files Finder; `discovery` may inventory. `GOAL=count` changes **only** when to stop after Verifier confirmations, not the inventory or Finder plan. No persistent coverage database exists and `findings.txt` is unchanged.

To verify real native nested delegation, run [Stage 3 Coordinator acceptance](tests/manual/inventory-coordinator.md) in Codex CLI (also see `tests/manual/surface-inventory.md`). No real native tests have been performed by a GitHub-only editing session. Manual native Codex scenarios check real delegation and numbered tool traces; static schema parsing cannot prove source-analysis correctness.

## Unified source locations (0.7.0)

All agents use a project-relative `path:line[-endLine] [| comment]` reference, without mandatory copied code:

```text
src/FileService.cs:42
src/FileService.cs:42-58 | Suspicious path operation
```

Agents take line numbers from `rg -n`, `rg -n -C 5` or `nl -ba ... | sed -n ...`, never from memory. Finder emits two-line FINDING/REVIEW/ASSESSED records in [the compact protocol](schemas/finder-results.lines.md); every FINDING requires a short ` | concrete suspicion` comment so Investigator receives the original hypothesis, not just a location; Inventory uses [location TSV](schemas/surface-inventory.lines.md); Map/Investigator/Verifier use short source-location text records rather than JSON or copied code. In full mode File Scanner verifies numbered source evidence and line bounds; Root checks returned location syntax and assignment provenance. Ranges can be passed directly to the next agent with a small context margin; overlap alone is not proof of one vulnerability. Existing `file:line SEC-ID` history remains unchanged. [Full specification](references/source-locations.md).

### Map, Investigator and Verifier output (0.8.0)

Map returns `P category` plus a numbered location and optional `LIMIT` (or `NO_PRIORITIES`). Investigator returns `STATUS`, `WHY`, numbered evidence and optional `NEED path`. Verifier returns `STATUS`, `WHY`, numbered evidence, and `SEVERITY` only for confirmed findings. File Scanner owns task-local candidates and validates full-mode source evidence; Root owns global identities and preserves the existing counterevidence and independent-verification requirements. See [Map](schemas/threat-model.lines.md), [Investigator](schemas/investigation.lines.md), [Verifier](schemas/verification.lines.md).

## Reporting and persistent history

By default, the report is **returned in Codex**, with Surface coverage and confirmed findings (if any), evidence, exclusions, actual inspected and unexamined scope, consumed budgets, and a stop reason. It does not create a file unless requested. The installed package and Codex cache are read-only during audit. Optional file output is restricted to a sandbox-approved data directory **outside** the target and plugin, such as `~/.security-auditor/reports/<project-key>/`.

When a secret is found, the local Codex report (and an explicitly requested local `OUTPUT` report) shows its **complete value** as read from source, with `Warning: Rotate if active.` beside it. Finder/Investigator/Verifier handoffs contain locations and evidence, not repeated secret strings. A literal alone does **not** prove an active credential or confirmed vulnerability; those decisions still require independent evidence. Local reports with secrets should not be shared as-is. There is no redaction option.

`SCAN_MODE=FullScan` and `SCAN_MODE=IncrementalScan` are available only with MODE=full. They require a writable, approved, persistent per-project history path, e.g. `~/.security-auditor/findings/<project-key>/findings.txt`, where the stable project key is based on the target root. `FullScan` validates and resets once before delegation; `IncrementalScan` requires existing history and never silently becomes a new FullScan. Without SCAN_MODE, smoke/discovery/full remain stateless. History rows use the unchanged format:

```text
src/FileService.cs:40 SEC-031
```

Finding history keys retain the exact `file:line SEC-ID` format and are not coverage indicators. The separate completed-file SEC list contains `path SEC-ID` only after a fully evidenced check. Root may skip a candidate only when it can establish that the same issue was already reviewed; sharing a method/line and SEC ID alone is insufficient, so uncertain candidates remain eligible for investigation. Root updates history immediately after a File Scanner-accepted Investigator `not_issue` or independent Verifier `confirmed`/`false_positive`, not after inconclusive work. On inaccessible data directory, missing IncrementalScan history, symlink/path escape or write failure the audit returns `BLOCKED`; it does not bypass sandbox restrictions. Use a **different FINDINGS_FILE per project**.

## Failure handling and verification

A plugin listed by the CLI only establishes *discovery*, not functioning delegation. The host must offer a native generic spawn/wait interface with fresh child context; otherwise `$security-audit` reports `BLOCKED` and must not mimic the workflow in one thread. Codex Desktop may differ from CLI. Inspect the **actual trace** for native spawn, returned agent ID, wait, absolute ROLE_SKILL reading, subsequent Finder/Investigator/Verifier, and no target writes. Do not regard a narrative claiming that agents ran as a smoke pass.

Manual acceptance scenarios in `tests/manual/` use real native Codex agents and an external authorized sample project. There is no executable audit engine or simulated-LLM test runner. The optional PowerShell script is a separate developer-only installer, never used as an audit runtime.

### Smoke prompt (from an unrelated project)

```text
$security-audit
MODE=smoke
Проверь текущий проект.
Запусти один Finder через обычный нативный subagent.
Не изменяй проект.
```

### Full E2E prompt (from an unrelated project)

```text
$security-audit
Проверь текущий проект на Path Traversal.
Найди до одной подтверждённой уязвимости.
MODE=full
```

Confirm Inventory Coordinator → Inventory → optional Map → Scheduler → File Scanner → Finder → Investigator → independent Verifier, budget and limitations, immutable target, and separate installed skill paths. Exact native trace validation is required; static tests and Codex plugin listing cannot replace it.
