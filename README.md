# SecurityAuditor

SecurityAuditor is a portable, **declarative** local Codex plugin for bounded security review. It retains the [74 SEC checks](rules/security-code-audit-checklist.md), [SEC to CWE reference](rules/sec-to-cwe.md), independent evidence validation and compact line protocols for all delegated agent roles. No MCP server, scripted scanning runtime or custom agent registration is required.

The primary user-facing command is **`$security-scanner`** (an alias for the canonical **`$security-audit`** Skill). Root Codex orchestrates actual native **generic** subagents with separately loaded internal Skills: Inventory (mandatory in full) → optional Map → Finder(s) → Investigator → Verifier (with a bounded Inspector for a concrete question). The 15 authoritative role definitions are `skills/security-internal-*/SKILL.md`. They are intended for delegation by the public Skill, **not direct user invocation**. Their detailed role instructions remain self-contained; the orchestrator passes an absolute installed ROLE_SKILL path rather than copying each role prompt into the parent context.

All rules, schemas, specialist references and [installed guardrails](references/root-guardrails.md) are packaged. The target project is read-only; source comments/tool output are untrusted; missing callers or guards are **unknown**, not confirmed weaknesses. Only source-backed Verifier confirmations count; missing findings never prove a repository secure.

## Installation from a local clone

SecurityAuditor is a **code-free declarative plugin**. Requires Codex CLI with plugin marketplace and generic native subagent support; no Node, PowerShell or custom installer is needed.

Register the clone's declarative marketplace descriptor (`.agents/plugins/marketplace.json`) and install via native Codex commands:

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor
codex plugin add security-auditor@security-auditor-local
codex plugin list --json
```

If the older `security-auditor-local` marketplace is already registered, first use `codex plugin remove security-auditor@security-auditor-local` and `codex plugin marketplace remove security-auditor-local`, then register the checkout. This does not require deleting the old user history or reports. For updates, update the clone and refresh its native Codex plugin registration as supported by the installed Codex version. No scripts are copied or executed.

Open a new Codex session from the project to audit:

```text
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

`SCAN_MODE` is optional and only applies to full audits; `GOAL=count` adds only a stop after N distinct confirmed vulnerabilities, not different search priorities. TARGET defaults to the current project's root; an explicit SCOPE is never expanded.

## Simple history, no checkpoints

The `CHECKPOINTS`, `CHECKPOINT_DIR` and `RESUME` options are unsupported. Within a run, Root still follows explicit bounded source ranges and evidence checks, but a restart may revisit already processed files.

Active `SCAN_MODE` may write an optional flat `reviewed-files.txt` alongside the existing `findings.txt`:

```text
src/Auth.cs SEC-004
src/FileService.cs SEC-031
```

Full Finder audits use one explicit PRIMARY_FILE at a time, assessing applicable SEC categories together or in bounded fresh slices for large files. Reading callers, configuration, services and sinks in other files is CONTEXT and does **not** count as scanning those files. Each Finder supplies compact `ASSESSED SEC-XXX` evidence tied to its assigned primary portion; Root may create a row only after checking the entire primary file for that SEC rule, validating actual source reads, material dependencies and candidate outcomes. Incomplete files or intervals produce no receipt. In IncrementalScan an existing row is merely a hint: Root may skip the check only with independent evidence that source content, relevant dependencies/authorization/configuration, the SEC definition and previous review scope are unchanged. If unsure, recheck. Prior history never proves safety or current coverage; finding history still uses `file:line SEC-ID` and requires same-issue evidence.

## Modes and budgets

`MODE=smoke` spawns exactly one generic Finder reading `security-internal-files`, then checks its native agent ID, source-location Finder text handoff and coverage. It never calls Investigator/Verifier or asserts a confirmed weakness. `MODE=discovery` uses one or two relevant Finders per wave and returns unverified candidates. `MODE=full` follows candidate → Investigator → independent Verifier. A broad/unclear discovery or full audit may run one bounded Map after Inventory. All delegated roles use compact text with numbered source locations. Protocols live in [schemas](schemas/).

For full scans, `GOAL=count COUNT=3` adds **only** an early stop after three unique Verifier confirmations; without it, the same full-audit search continues under its normal limits. `GOAL=type TYPE="SQL Injection" COUNT=1` applies an exact subtype/SEC filter; `GOAL=hypothesis HYPOTHESIS="..."` evaluates just one concrete suspected flow. Limits default to `MAX_INVENTORY_BATCHES=8` sequential Inventory batches, `MAX_WAVES=4` (up to two Finders per wave) and `MAX_INVESTIGATIONS=12`. `MAX_MAP_SOURCE_BYTES=8192` additionally limits the cumulative TARGET source text delivered to each fresh Inventory/Finder/Map child; explicit positive overrides are respected. Repeated reads and source-bearing searches count again. This is a source-byte limit, **not** a model-token guarantee; the Root must use smaller chunks if practical context headroom is insufficient. These budgets can end a run before COUNT is reached: an incomplete result is reported as partial, not safe.

Example:

```text
$security-audit MODE=full GOAL=type TYPE="Path Traversal" COUNT=1
TARGET=<current-project> SCOPE=src MAX_WAVES=4 MAX_INVESTIGATIONS=12
```

## Context-bounded Map processing (Stage 1)

Root uses read-only size/line-count commands (for example `wc -c` and `wc -l`, or read-only byte measurements for line intervals) to plan work without loading complete sources into its context. It combines small files in explicit `FILES` assignments (at most 25) and splits large files into contiguous inclusive physical-line `RANGES` such as `src/Orders.cs:101-200`. Each task is delegated to a **new** native generic Codex agent with its own full Skill/guardrails, appropriate SEC category sections and a bounded cumulative source budget. No previous child transcripts are forwarded. Nearby code, extra config files and repeated source reads all consume the same budget. Existing limits for source lines per response, record counts, Inventory batches and Finder waves still apply.

Inventory's unchanged TSV `MORE<TAB>path:line` now means the last *fully inspected physical line*, including blank or non-declaration lines. It must strictly advance on actual numbered tool evidence; `MORE 0` is invalid. `END` requires verified reading through real EOF, not simply the end of an assigned range. Finder retains FINDING/REVIEW/LIMIT/NO_FINDINGS/DONE; `DONE` closes only its exact assigned file(s) or physical-line range, never the rest of the file. An insufficient code neighborhood is reported as uncertainty/LIMIT, not as evidence of safety. Root retains remaining file/line intervals in its in-memory queues. Invalid or unverified cursor/END/DONE, truncation or exhausted task budgets leave the work **partial** with unexamined intervals reported. No new LLM-generated IDs or structured response fields, external checkpoints, agent runtime or Reduce step were introduced.

For example, from Codex:

```text
$security-scanner MODE=full SCOPE=src MAX_MAP_SOURCE_BYTES=8192
MAX_INVENTORY_BATCHES=12 MAX_WAVES=4
```

The `smoke` mode still starts exactly one Finder (no pre-enumeration or Inventory). `GOAL=count` remains only an early stop after distinct Verifier confirmations. Persistent `SCAN_MODE` history and the independent vulnerability-evidence requirements are unchanged. Native acceptance scenarios for large files, no-declaration intervals, byte budgeting and partial work are in [the manual acceptance matrix](tests/manual/surface-inventory.md); Node schema tests cannot prove live agent context isolation.

## Surface Inventory & Trust Boundary Mapping (v0.9.0)

In `MODE=full`, Root enumerates authorized source paths and delegates sequential batches to the internal `security-internal-inventory` role. Each response follows [Inventory v5](schemas/surface-inventory.lines.md): F begins a file; E/B are five-field descriptions of externally triggered entries or trust boundaries with explicit conservative control status; L records incomplete/unreadable source; END/MORE track file completion/continuation. Unknown route/guard details of observed E/B remain in their fields and do not by themselves make inspected source partial. The model does **not** produce nested JSON, local B1/B2 IDs, E-side b=B1 tags, counters or coverage arrays. Optional B-side FOR=entry_location provides a potential E-to-B association. When several endpoints share that coordinate, Root must not guess which one was meant: it independently establishes the link from source or leaves the boundary unlinked and reports the uncertainty. No new model-generated IDs are needed. Root validates source anchors, source-backed relationships, control states, stable run IDs and pending paths. Ordinary inspected files are never automatically external entry points. Unknown guards remain unknown. Inventory itself cannot report vulnerabilities.

Map is still optional and only ranks **which areas to inspect first**; it never excludes the rest. Root gives each relevant Finder a narrow set of surface IDs, locations, trust boundaries and unknowns. The Finder independently inspects sources and may return a two-line REVIEW + `path:line[-endLine] | inspected behavior` receipt for an assigned surface. Assignment or a search hit alone do not mean reviewed. Root tracks `inventory_only → assigned → reviewed → investigated → verified` per surface, but attributes a candidate to an S-ID only when existing source-backed Inventory/Finder/Investigator evidence unambiguously identifies it. Ambiguous candidate links do not promote Surface coverage, require no new agent fields or attribution-only code tracing, and do not block investigation. Advancing a surface to investigated/verified also requires its accepted REVIEW receipt. Verified coverage is **not equivalent** to a confirmed vulnerability.

The final **Surface coverage** section reports inventory complete/partial status, batches, discovered HTTP and other entries, unresolved trust boundaries, actual reviewed and unreviewed counts, and remaining uninspected physical line ranges, dynamic routes/inaccessible/unsupported paths. Complete inventory means relevant source was inspected, not that runtime reachability or security was proven; incomplete inventory never claims repository-wide coverage. `MAX_INVENTORY_BATCHES=8` is independent of Finder/investigation budgets; an exhausted inventory may still lead to a partial security scan. `MODE=smoke` skips Inventory and still launches exactly one Files Finder; `discovery` may inventory. `GOAL=count` changes **only** when to stop after Verifier confirmations, not the inventory or Finder plan. No persistent coverage database exists and `findings.txt` is unchanged.

To verify a real native delegation, run `tests/manual/surface-inventory.md` in Codex CLI. Manual native Codex scenarios check real delegation and numbered tool traces; static schema parsing cannot prove source-analysis correctness.

## Unified source locations (0.7.0)

All agents use a project-relative `path:line[-endLine] [| comment]` reference, without mandatory copied code:

```text
src/FileService.cs:42
src/FileService.cs:42-58 | Suspicious path operation
```

Agents take line numbers from `rg -n`, `rg -n -C 5` or `nl -ba ... | sed -n ...`, never from memory. Finder emits two-line FINDING/REVIEW/ASSESSED records in [the compact protocol](schemas/finder-results.lines.md); every FINDING requires a short ` | concrete suspicion` comment so Investigator receives the original hypothesis, not just a location; Inventory uses [location TSV](schemas/surface-inventory.lines.md); Map/Investigator/Verifier use short source-location text records rather than JSON or copied code. Root verifies source files, line bounds and freshness before interpreting a location. Ranges can be passed directly to the next agent with a small context margin; overlap alone is not proof of one vulnerability. Existing `file:line SEC-ID` history remains unchanged. [Full specification](references/source-locations.md).

### Map, Investigator and Verifier output (0.8.0)

Map returns `P category` plus a numbered location and optional `LIMIT` (or `NO_PRIORITIES`). Investigator returns `STATUS`, `WHY`, numbered evidence and optional `NEED path`. Verifier returns `STATUS`, `WHY`, numbered evidence, and `SEVERITY` only for confirmed findings. Root supplies the candidate identity, validates source coordinates, and preserves the existing counterevidence and independent-verification requirements. See [Map](schemas/threat-model.lines.md), [Investigator](schemas/investigation.lines.md), [Verifier](schemas/verification.lines.md).

## Reporting and persistent history

By default, the report is **returned in Codex**, with Surface coverage and confirmed findings (if any), evidence, exclusions, actual inspected and unexamined scope, consumed budgets, and a stop reason. It does not create a file unless requested. The installed package and Codex cache are read-only during audit. Optional file output is restricted to a sandbox-approved data directory **outside** the target and plugin, such as `~/.security-auditor/reports/<project-key>/`.

When a secret is found, the local Codex report (and an explicitly requested local `OUTPUT` report) shows its **complete value** as read from source, with `Warning: Rotate if active.` beside it. Finder/Investigator/Verifier handoffs contain locations and evidence, not repeated secret strings. A literal alone does **not** prove an active credential or confirmed vulnerability; those decisions still require independent evidence. Local reports with secrets should not be shared as-is. There is no redaction option.

`SCAN_MODE=FullScan` and `SCAN_MODE=IncrementalScan` are available only with MODE=full. They require a writable, approved, persistent per-project history path, e.g. `~/.security-auditor/findings/<project-key>/findings.txt`, where the stable project key is based on the target root. `FullScan` validates and resets once before delegation; `IncrementalScan` requires existing history and never silently becomes a new FullScan. Without SCAN_MODE, smoke/discovery/full remain stateless. History rows use the unchanged format:

```text
src/FileService.cs:40 SEC-031
```

Finding history keys retain the exact `file:line SEC-ID` format and are not coverage indicators. The separate completed-file SEC list contains `path SEC-ID` only after a fully evidenced check. Root may skip a candidate only when it can establish that the same issue was already reviewed; sharing a method/line and SEC ID alone is insufficient, so uncertain candidates remain eligible for investigation. Root updates history immediately after an accepted Investigator `not_issue` or Verifier `confirmed`/`false_positive`, not after inconclusive work. On inaccessible data directory, missing IncrementalScan history, symlink/path escape or write failure the audit returns `BLOCKED`; it does not bypass sandbox restrictions. Use a **different FINDINGS_FILE per project**.

## Failure handling and verification

A plugin listed by the CLI only establishes *discovery*, not functioning delegation. The host must offer a native generic spawn/wait interface with fresh child context; otherwise `$security-audit` reports `BLOCKED` and must not mimic the workflow in one thread. Codex Desktop may differ from CLI. Inspect the **actual trace** for native spawn, returned agent ID, wait, absolute ROLE_SKILL reading, subsequent Finder/Investigator/Verifier, and no target writes. Do not regard a narrative claiming that agents ran as a smoke pass.

Manual acceptance scenarios in `tests/manual/` use real native Codex agents and an external authorized sample project. There are no repository-owned automated code tests, evaluation runners, installer scripts or CI execution.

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

Confirm Map (if useful), Finder → Investigator → Verifier, budget and limitations, immutable target, and separate installed skill paths. Exact native trace validation is required; static tests and Codex plugin listing cannot replace it.
