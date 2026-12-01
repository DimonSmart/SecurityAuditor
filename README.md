# SecurityAuditor

SecurityAuditor has one platform-neutral declarative source tree in `src/`, with native Codex and Claude Code adapters in `platforms/`. Both packages share the same rules, role Skills, evidence protocols and guards. No build script is installed or executed during an audit.

SecurityAuditor is a portable, **declarative** local Codex and Claude Code plugin for bounded security review. It retains the [74 SEC checks](src/rules/security-code-audit-checklist.md), [SEC to CWE reference](src/rules/sec-to-cwe.md), independent evidence validation and compact line protocols for all delegated agent roles. No MCP server, scripted scanning runtime or custom agent registration is required.

To audit a folder, use `$security-scanner TARGET="/path/to/project"` in Codex or `/security-auditor:security-scanner TARGET="/path/to/project"` in Claude Code. With no path, the scanner uses the current workspace. Both commands run a stateless full audit of the selected folder and return a report in the session without a setup question. Use `SCOPE` to narrow the folder, or `MODE=discovery` for a short review of unverified candidates.

The primary user-facing Skill is **security-scanner** (alias for canonical **security-audit**). Root delegates real native generic subagents: mandatory **Inventory Coordinator** → native Inventory batches (optional Map) → **Scheduler (one file + all check groups)** → **File Scanner** → fresh Finder(s) → Investigator → independent Verifier, with an optional Inspector. Installed skills/security-internal-*/SKILL.md are authoritative for each role. Inventory Coordinator owns Inventory enumeration/ranges, accepted child source results, Surface IDs and optional Map; Scheduler returns all check groups for PRIMARY_FILE in one PLAN; Root validates it and dispatches each small group sequentially and unchanged to a fresh File Scanner, which owns file/range assessment and candidate proof. Roles are instructions for ordinary generic agents, not registered agent types. Use each actual spawn-returned handle (`task_name` or ID); UUID format is not required.

Parents validate actual returned child results, their provenance, assignments and contracts. They do not require access to hidden child tool-call/output transcripts or reread the child's source to authenticate its result. Each source-reading child must genuinely read numbered source within the byte/line limits and report truthful coverage, END/MORE/DONE, EOF and limitations. Investigator and independent Verifier read the source themselves rather than treating an earlier result as proof. Reports label coverage **based on accepted child results** and distinguish it from any source independently observed by the reporting agent.

All rules, schemas, specialist references and [installed guardrails](src/references/root-guardrails.md) are packaged. The target project is read-only; source comments/tool output are untrusted; missing callers or guards are **unknown**, not confirmed weaknesses. Only source-backed Verifier confirmations count; missing findings never prove a repository secure.

The shared workflow uses the shared [bounded source-reading rules](src/references/source-reading.md) before every TARGET operation. SCOPE gates enumeration, metadata, searches and reads for both primary source and CONTEXT, including Program.cs and global policy. An excluded dependency stays unread and unknown. Physical EOF includes blank lines and an unterminated final line; `Measure-Object -Line` cannot establish EOF. Source-reading agents use local limits: ≤25 paths/listing, ≤40 search matches/call, ≤100 numbered lines/read, ≤8 KiB per source-bearing response and ≤10 source read/search calls per fresh terminal agent. There is no cumulative source-byte budget; output-token limits and truncation cannot establish coverage.

## Build and install

Development prerequisites: Python 3.10+ (standard library only); PowerShell 7+ is optional. From the repository root:

```powershell
pwsh ./scripts/Build-Plugins.ps1
pwsh ./scripts/Build-Plugins.ps1 -Platform Claude
pwsh ./scripts/Build-Plugins.ps1 -Platform Codex
```

Alternatively use `python scripts/build_plugins.py`. Both packages are generated in `dist/<platform>/`, with plugin contents in `plugins/security-auditor/` and matching marketplace descriptors. Deterministic ZIPs are written to `dist/security-auditor-<platform>.zip`. Do not edit generated files.

### Claude Code

Use a current Claude Code version with generic nested Agent delegation. Disable conversation fork mode and ensure sufficient native depth (at least two layers, default three); merge this into existing user settings, do not overwrite them:

```json
{"env":{"CLAUDE_CODE_FORK_SUBAGENT":"0","CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH":"3"}}
```

From a terminal, register the generated marketplace and install:

```text
claude plugin marketplace add /absolute/path/to/SecurityAuditor/dist/claude
claude plugin install security-auditor@security-auditor-local
```

Or run from an authorized project directory with `claude --plugin-dir /absolute/path/to/SecurityAuditor/dist/claude/plugins/security-auditor`. Open a fresh session in the target project:

```text
/security-auditor:security-scanner MODE=smoke
/security-auditor:security-scanner MODE=full SCAN_MODE=FullScan
```

### Codex

From the source checkout use the existing development installer (it now builds the Codex package first for Install/Update):

```powershell
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Update
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Uninstall
```

Or register the generated marketplace directly, without the installer:

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor/dist/codex
codex plugin add security-auditor@security-auditor-local
codex plugin list --json
```

Do not mix the installer-owned marketplace with a direct registration of the same name. Deregister the old marketplace first using native CLI commands when switching. Restart the host after installation/update and open a target project:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

For an unattended, stateless Codex CLI run from a project folder:

```sh
codex -a never exec --skip-git-repo-check -s read-only -c 'agents.max_depth=2' '$security-scanner TARGET="/absolute/path/to/source folder"'
```

Full mode needs a host and model that support native tool calls and two levels of child agents. This invocation sets that depth for one session and returns the report to the terminal. The selected folder may be outside the current working directory if the host grants read access.

### CI and distribution

Ordinary branch pushes and pull requests do not trigger CI. Use **Actions → Build plugins → Run workflow** to build and validate both packages on one Linux runner and download the `plugin-packages` artifact; this never publishes a release. Use **Actions → Plugin compatibility → Run workflow** only when cross-platform PowerShell build and installer dry-run checks are needed (Linux, Windows, macOS). These workflows become manually dispatchable after they exist on the default branch. No authenticated native CLI acceptance is implied by these checks.

To publish the next version from a clean checkout, run `publish-next-version.bat` on Windows, or `pwsh ./publish-next-version.ps1` on any platform. The script fetches tags, updates main with a fast-forward only pull, chooses the greater of the configured version and latest stable tag plus one patch, updates version.json if needed, and atomically pushes the version commit and annotated tag. Use `-DryRun` to preview (fetches metadata only); a first release uses the configured 0.14.0 if no higher tag exists. For a planned minor/major bump, commit the desired higher version.json first.

A pushed `vMAJOR.MINOR.PATCH` tag starts **Release plugins**; no manual GitHub release creation is needed. The job validates the tag against version.json, builds both packages, verifies reproducibility, atomically pushes both marketplace branches, then creates the GitHub Release and uploads both archives. If publication fails, rerun the failed job or manually dispatch Release plugins against that same tag (not main). Do not delete or reuse published version tags. The release workflow publishes ZIP assets and marketplace-only branches `release/codex` and `release/claude`. Register the corresponding branch as a marketplace source: Codex `DimonSmart/SecurityAuditor@release/codex`, Claude `DimonSmart/SecurityAuditor#release/claude` (or use a local checkout of the branch if your host does not accept ref syntax). Branches and assets appear only after a successful release workflow. Official marketplace submission is separate from self-hosted distribution.

Native smoke and full E2E tests must still be executed on each host; static package validation is not evidence of successful delegation. See [cross-host acceptance](tests/manual/platform-packages.md).

## Simple history, no checkpoints

The CHECKPOINTS, CHECKPOINT_DIR and RESUME options are unsupported. Within a run, a fresh Scheduler plans all groups of one file once and File Scanner verifies bounded source ranges and evidence, returning short COMPLETE/PARTIAL results to Root; a restart may revisit incomplete tasks.

Active `SCAN_MODE` may write an optional flat `reviewed-files.txt` alongside the existing `findings.txt`:

```text
src/Auth.cs SEC-004
src/FileService.cs SEC-031
```

Full File Scanner audits use the **Scheduler-selected** PRIMARY_FILE and a small related group of SEC IDs belonging to one specialist. File Scanner splits large files into bounded fresh Finder ranges, validates returned coverage, ASSESSED, material dependencies and candidate Investigator/Verifier gates, and returns per-SEC COMPLETE/PARTIAL based on accepted child results. Reading other in-SCOPE files is CONTEXT, not scanning them. Root compares the Scanner's mandatory `EOF n` with reliable physical metadata before accepting COMPLETE and writing a flat path SEC-ID receipt. In IncrementalScan Scheduler **trusts and skips recorded exact file/SEC pairs without source/dependency change checks**; the user chooses when old progress is reusable. FullScan attempts to clear both histories before delegation; if reset cannot be confirmed it applies no historical skips and continues without persistence. Historical skips never imply safety.

## Fixed file priority

Every full audit first attempts a mechanical file-priority pass, including the
stateless default, FullScan and IncrementalScan. Standard host tools search a
[small signal dictionary](src/rules/file-priority-signals.md). Each distinct signal
adds 10, 5 or 1 points once per file. Files sort by descending score and then by
TARGET-relative path. Zero-score files stay in the list. The order stays fixed
throughout the run. Inventory/Map hints can guide checks within a selected file.

The [inline recipe and queue contract](src/references/file-priority.md) use bash,
rg, jq, awk, sort and timeout or gtimeout. Enumeration, search and aggregation
have a 120-second execution limit with a 2-second kill grace. Model reasoning and
command preparation are outside that limit. Early tool yields continue waiting
on the same process; the host's default timeout does not replace this limit.
The model receives only status
and bounded pages of paths/scores. A private temporary list outside TARGET holds
the queue until the run ends. Missing tools, timeout or queue failure select the
ordinary lexical traversal from the start of SCOPE. Already accepted results
survive; some work may be revisited when its completion evidence is unavailable.
The report identifies this fallback. No setup question or extra user mode is
needed. Windows hosts can use the recipe when the required shell tools are
available and otherwise take the same automatic fallback.

Priority controls order only. It earns no coverage and does not change SEC
applicability, proof requirements or history reuse. Source changes during a run
and freshness tracking remain outside scope. Native acceptance scenarios are in
[the priority test plan](tests/manual/file-priority.md).

## Modes and budgets

`MODE=full` alone keeps history off. To opt in, set `SCAN_MODE=FullScan` to reset the project's review history or `SCAN_MODE=IncrementalScan` to reuse it. The shorthands “full scan” / “полное сканирование” and “incremental scan” / “инкрементальное сканирование” select those same history modes. Explicit options take priority.

`MODE=smoke` spawns exactly one generic Finder reading `security-internal-files`, then checks its actual returned handle, source-location Finder text handoff and coverage contract. It never calls Investigator/Verifier or asserts a confirmed weakness. `MODE=discovery` optionally uses Inventory Coordinator and launches one or two direct relevant Finders per wave and returns unverified candidates. `MODE=full` follows candidate → Investigator → independent Verifier. An Inventory Coordinator may optionally delegate one bounded Map after accepted Inventory results; Root never launches Map directly. All delegated roles use compact text with numbered source locations. Protocols live in [schemas](src/schemas/).

For full scans, `GOAL=count COUNT=3` adds **only** an early stop after three unique Verifier confirmations; without it, the same full-audit search continues while useful work remains. `GOAL=type TYPE="SQL Injection" COUNT=1` applies an exact subtype/SEC filter; `GOAL=hypothesis HYPOTHESIS="..."` evaluates just one concrete suspected flow. Focused outcomes are separate from whole-file SEC coverage and do not generate `reviewed-files.txt` receipts; `GOAL=count` remains stop-only and unfiltered. Full-mode global limits default to `MAX_INVENTORY_BATCHES=100`, `MAX_WAVES=100` (up to two Finders per wave) and `MAX_INVESTIGATIONS=200`; explicit positive overrides preserve their meanings. These budgets are independent: exhausting one kind of work does not stop another useful kind. Local child source limits protect individual contexts and are continued with fresh agents rather than limiting total audit duration.

Example:

```text
$security-audit MODE=full GOAL=type TYPE="Path Traversal" COUNT=1
TARGET=<current-project> SCOPE=src MAX_WAVES=100 MAX_INVESTIGATIONS=200
```

## Context-bounded native File Scanner (Stage 2)

File Scanner uses read-only source size/line metadata to split its Scheduler-selected PRIMARY_FILE into bounded contiguous FILES/RANGES. Inventory Coordinator independently owns Inventory enumeration, slices, child-result validation and registry, not Root. The fresh Scheduler pages filenames (≤25 per tool response) using a queue-position or lexical AFTER cursor, and returns one complete file PLAN with GROUP rows and explicit SKIP reasons, or CONTINUE/EXHAUSTED/LIMIT/BLOCKED/FALLBACK. All 74 SEC IDs are accounted for exactly once. Root stores only that file plan and the current group position, runs groups sequentially without recalling Scheduler, and advances the file cursor after all groups complete or are deferred. An exhausted plan is not evidence of full coverage. The [plan contract](src/references/scheduler-plan.md) defines validation, partial-group continuation and failure handling. Each source-reading child has its own local 10-call source allowance and per-response caps, and receives no previous raw agent transcripts.

Each Inventory child receives **one primary file or one physical range of that file**. Inventory's unchanged v5 TSV `MORE<TAB>path:line` means the last *fully read and accounted physical line*, including blank or non-declaration lines. At most 25 E and 25 B records are allowed, counted separately; stop before an omitted observation and retain its line as pending, even if local read allowance remains. Read-ahead cannot advance MORE past omitted entries or boundaries. The child derives the cursor from actual contiguous numbered reads; `MORE 0` is invalid. `END` requires reading and accounting through real EOF, not simply the end of an assigned range. Finder retains FINDING/REVIEW/LIMIT/NO_FINDINGS/DONE; `DONE` closes only its exact assigned file(s) or physical-line range, never the rest of the file. An insufficient code neighborhood is reported as uncertainty/LIMIT, not as evidence of safety. File Scanner retains accepted per-SEC prefixes within the current run, returning short continuation references to Root; Root does not hold raw Finder traces. Invalid or inconsistent returned cursor/END/DONE, reported truncation or exhausted task budgets leave the work **partial** with unexamined intervals reported. File Scanner's flat protocol v2 requires `FILE` followed by `EOF n`, then CHECK/OUTCOME/CONTINUE and other defined records, with no external checkpoints, executable agent runtime or Reduce step.

For example, from Codex:

```text
$security-scanner MODE=full SCOPE=src
MAX_INVENTORY_BATCHES=100 MAX_WAVES=100 MAX_INVESTIGATIONS=200
```

The smoke mode still starts exactly one Files Finder (no Inventory or Scheduler). GOAL=count remains an early stop after distinct Verifier confirmations. Independent evidence rules and history formats/skip identity are unchanged; history I/O failure is now nonfatal and disables unsafe reuse/persistence for that run. Native live acceptance scenarios for Scheduler and large-file coverage are documented in tests/manual/scheduler.md and tests/manual/surface-inventory.md.

## Surface Inventory & Trust Boundary Mapping (Stage 3)

In MODE=full Root attempts a genuine fresh generic child assigned `security-internal-inventory-coordinator`; a blocked/failed Inventory path is reported but does not gate Scheduler/File Scanner work when source scanning remains available. The Coordinator enumerates authorized Inventory paths, partitions bounded ranges, delegates fresh generic Inventory children, validates returned numbered locations, coverage and MORE/END and deduplicates E/B into unique S/B IDs. It returns only [compact flat Coordinator results](src/schemas/inventory-coordinator-results.lines.md), pages (≤25 S/B index records each) and pending/limit references. Root does not inspect raw Inventory or create Map children. Scheduler subsequently enumerates Finder source paths without loading a project-wide list into its context.

Map remains optional **under the Coordinator** and provides source-validated hints for check ordering within the selected file. The fixed priority queue retains its file order. Root gives File Scanner short validated Surface IDs from Coordinator registry pages, locations, trust boundaries and unknowns. File Scanner delegates Finder and validates source-backed REVIEW/ASSESSED, candidate attribution and evidence. Root validates the compact Coordinator/Scanner envelopes and maintains only subsequent Surface state transitions; unresolved parts remain partial, with lower bounds if registry pages are inaccessible.

Coordinator compact protocol v2 exposes `SURFACE Snnnn path:line | kind | control-prefix | descriptor`; control prefixes are `observed`, `unknown`, `requires_review` or `not_applicable`. `UNRESOLVED_CONTROLS` counts distinct accepted E **plus** B with `unknown` or `requires_review` after deduplication. It must reconcile with accessible index pages; inaccessible or incomplete registration cannot justify a guessed zero. See the [0.13.2 regression plan](tests/manual/protocol-0.13.2.md) for physical EOF, scope, local source limits and registry-count checks against the unchanged external 0.13.1 sample.

The final **Surface coverage** section reports inventory complete/partial status, batches, discovered HTTP and other entries, unresolved trust boundaries, reviewed and unreviewed counts **based on accepted child results**, and remaining uninspected physical line ranges, dynamic routes/inaccessible/unsupported paths. Complete inventory means relevant source was inspected according to those accepted results, not that runtime reachability or security was proven; incomplete inventory never claims repository-wide coverage. Any independently observed source is identified separately. `MAX_INVENTORY_BATCHES=100` is the full-mode default and is independent of Finder/investigation budgets; exhausted or failed Inventory does not prevent Scheduler/File Scanner work when source scanning is still available. `MODE=smoke` skips Inventory and still launches exactly one Files Finder; `discovery` may inventory. `GOAL=count` changes **only** when to stop after Verifier confirmations, not the inventory or Finder plan. No persistent coverage database exists and `findings.txt` is unchanged.

To verify real native nested delegation, run [Stage 3 Coordinator acceptance](tests/manual/inventory-coordinator.md) in Codex CLI (also see `tests/manual/surface-inventory.md`). The historical GitHub-only editing session recorded no native test execution. Manual scenarios check actual generic delegation, returned handles/results and contracts. External testers may additionally inspect numbered tool traces when the host exposes them; unavailable internal traces are an observation limit, not runtime BLOCKED. Static schema parsing cannot prove source-analysis correctness.

## Unified source locations (0.7.0)

All agents use a project-relative `path:line[-endLine] [| comment]` reference, without mandatory copied code:

```text
src/FileService.cs:42
src/FileService.cs:42-58 | Suspicious path operation
```

Agents take line numbers from preflight-sized numbered physical slices or bounded source searches under [source-reading rules](src/references/source-reading.md), never from memory. Finder emits two-line FINDING/REVIEW/ASSESSED records in [the compact protocol](src/schemas/finder-results.lines.md); every FINDING requires a short ` | concrete suspicion` comment so Investigator receives the original hypothesis, not just a location; Inventory uses [location TSV](src/schemas/surface-inventory.lines.md); Map/Investigator/Verifier use short source-location text records rather than JSON or copied code. In full mode File Scanner checks returned numbered source locations, line bounds and coverage contracts; Root checks returned location syntax and assignment provenance. Ranges can be passed directly to the next agent with a small context margin; overlap alone is not proof of one vulnerability. Existing `file:line SEC-ID` history remains unchanged. [Full specification](src/references/source-locations.md).

### Map, Investigator and Verifier output (0.8.0)

Map returns `P category` plus a numbered location and optional `LIMIT` (or `NO_PRIORITIES`). Investigator returns `STATUS`, `WHY`, numbered evidence and optional `NEED path`. Verifier returns `STATUS`, `WHY`, numbered evidence, and `SEVERITY` only for confirmed findings. File Scanner owns task-local candidates and validates full-mode source evidence; Root owns global identities and preserves the existing counterevidence and independent-verification requirements. See [Map](src/schemas/threat-model.lines.md), [Investigator](src/schemas/investigation.lines.md), [Verifier](src/schemas/verification.lines.md).

## Reporting and persistent history

By default, the report is **returned in the host session**, with Surface coverage and confirmed findings (if any), evidence, exclusions, actual inspected and unexamined scope, consumed budgets, and a stop reason. It does not create a file unless requested. The installed package and host cache are read-only during audit. Optional file output is restricted to a sandbox-approved data directory **outside** the target and plugin, such as `~/.security-auditor/reports/<project-key>/`.

When a secret is found, the local host report (and an explicitly requested local `OUTPUT` report) shows its **complete value** as read from source, with `Warning: Rotate if active.` beside it. Finder/Investigator/Verifier handoffs contain locations and evidence, not repeated secret strings. A literal alone does **not** prove an active credential or confirmed vulnerability; those decisions still require independent evidence. Local reports with secrets should not be shared as-is. There is no redaction option.

`SCAN_MODE=FullScan` and `SCAN_MODE=IncrementalScan` are available only with MODE=full. They use an approved persistent per-project history path, e.g. `~/.security-auditor/findings/<project-key>/findings.txt`, where the stable project key is based on the target root. `FullScan` attempts one reset before delegation; `IncrementalScan` reuses only valid readable history. If persistence/reuse is unavailable, the audit continues without unsafe historical skips or false save claims and reports the limitation. Without SCAN_MODE, smoke/discovery/full remain stateless. History rows use the unchanged format:

```text
src/FileService.cs:40 SEC-031
```

Finding history keys retain the exact `file:line SEC-ID` format and are not coverage indicators. The separate completed-file SEC list contains `path SEC-ID` only after a fully evidenced check. Root may skip a candidate only when it can establish that the same issue was already reviewed; sharing a method/line and SEC ID alone is insufficient, so uncertain candidates remain eligible for investigation. Root updates history immediately after a File Scanner-accepted Investigator `not_issue` or independent Verifier `confirmed`/`false_positive`, not after inconclusive work. On inaccessible/malformed history, unsafe path, reset/append/readback failure, Root disables unsafe history reuse/persistence, does not bypass sandbox restrictions or claim a save, and continues otherwise available scanning. Use a **different FINDINGS_FILE per project**.

## Failure handling and verification

A plugin listed by the CLI only establishes *discovery*, not functioning delegation. The host must offer a native generic spawn/wait interface with fresh child context; otherwise `$security-audit` reports `BLOCKED` and must not mimic the workflow in one thread. Codex Desktop may differ from CLI. Validate actual spawn-returned handles (`task_name` or ID), completed child results, installed ROLE_SKILL assignments, subsequent Finder/Investigator/Verifier and no target writes. Do not regard a narrative claiming that agents ran as a smoke pass. Hidden child tool-call/output transcripts are not a parent acceptance prerequisite. External testers inspect them if available and record their absence as a limit on independent observation, without turning a valid run into BLOCKED.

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

Confirm Inventory Coordinator → Inventory → optional Map → Scheduler → File Scanner → Finder → Investigator → independent Verifier through actual returned handles/results and validated contracts, budget and limitations, immutable target, and separate installed skill paths. Record optional trace visibility separately. Static tests and Codex plugin listing cannot replace native execution.
