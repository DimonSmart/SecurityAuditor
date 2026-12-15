# Architecture and data flow

[Back to README](../README.md) · [Usage](usage.md) · [Development](development.md)

SecurityAuditor is a declarative, host-native plugin with orchestrated and autonomous scan strategies. In the orchestrated workflow, its roles are Skills loaded by ordinary fresh generic agents, not registered custom agent types or standalone services. The same canonical source tree serves Codex and Claude Code. The host executes the workflow; no MCP server or custom scanning runtime is required.

## Scan strategies

![Orchestrated Scan versus Autonomous Scan](images/scan-strategies.svg)

| | Orchestrated Scan (full) | Autonomous Scan (Fast Scan) |
| --- | --- | --- |
| Search strategy | Prescribed workflow | Chosen by the current model |
| Coverage | Systematic, with explicit receipts and limits | Targeted, non-exhaustive |
| Evidence | Independent Verifier | Source-supported assessment by the scanning model |
| Native delegation | Required | Not required |
| History | Optional | None |

Fast Scan is a standalone [public Skill](../src/skills/security-fast-scan/SKILL.md) with a security checklist, safety boundaries and report requirements. It has no mandatory inventory, planning, ranking, delegation or coverage ledger. The model selects relevant entry points, files and investigation methods. It is intended for capable models and serves as a single-model baseline; performance is not guaranteed.

The remaining sections describe the existing orchestrated workflow, which is unchanged.

## 1. Agent hierarchy and control flow

![Native agent hierarchy, mechanical priority pass and report](images/architecture-overview.svg)

Root resolves TARGET/SCOPE, modes, goals and global budgets. In full mode it attempts the mechanical priority pass, then Inventory, then calls a fresh Scheduler for one complete file plan at a time. Root validates all 74 SEC IDs across GROUP/SKIP rows and delegates each group unchanged to File Scanner, without intermediate Scheduler calls. Scheduler does not launch File Scanner. Inventory Coordinator owns Inventory and optional Map; File Scanner owns its Finder, Investigator, independent Verifier and optional Inspector. Root may separately delegate a bounded Inspector comparison when candidate deduplication needs it.

Children return compact results associated with actual native handles. Parents validate provenance, scope, assignments, grammar, counters and consistency, not hidden child transcripts. Source-reading agents independently read numbered source. Root validates physical EOF before crediting full-file completion but does not redo the File Scanner's semantic proof.

Canonical references: [public Skill](../src/skills/security-audit/SKILL.md), [full workflow](../src/references/root-full-workflow.md), [run coordination](../src/references/run-coordination.md), [guardrails](../src/references/root-guardrails.md).

## 2. Risk-based file order

![Mechanical scoring, temporary queue and lexical fallback](images/priority-pipeline.svg)

The priority pass runs once in every full audit. Native shell tools match a small installed signal dictionary. Each distinct matching signal contributes 10, 5 or 1 points once per file. Every eligible file stays in the queue, including zero-score files. Apply the shared eligibility policy (tests excluded by default, with explicit exceptions). Sort by descending content score, descending file-type priority, then ascending TARGET-relative path. This is a risk heuristic, not evidence of vulnerability or coverage.

Root holds the validated eligible base, immutable ordered queue, counts and cursor. Scheduler consumes bounded pages (up to 25 rows) and plans every check for one selected file. Inventory/Map can influence check order only, not file order or eligibility.

The pass uses standard host tools, including Bash, ripgrep, Python 3 for mechanical filename and metadata classification, and text-processing commands. Enumeration has a finite host deadline and content scoring has a separate 120-second limit. Model preparation is outside this time limit. The strategy transitions one way from content priority to file-type priority to filtered lexical enumeration when the preceding stage is unavailable, preserving the eligible set and accepted results where possible. Some work may be revisited. The temporary directory is removed at run end; cleanup failure is reported.

See [eligibility policy](../src/rules/file-eligibility.md), [signal dictionary](../src/rules/file-priority-signals.md), [queue contract and inline recipe](../src/references/file-priority.md), [Scheduler Skill](../src/skills/security-internal-scheduler/SKILL.md).

## 3. Attack surface discovery

![Inventory batches, Surface Registry, optional Map and surface states](images/surface-inventory.svg)

Inventory Coordinator independently enumerates authorized source paths and partitions physical line ranges. Each fresh Inventory child inspects one file or range and returns source-anchored entry and boundary observations. Coordinator validates coverage and MORE/END, deduplicates entries and boundaries, assigns unique S/B identifiers and resolves boundary-to-entry links only when unambiguous.

The registry is **logical run-local state**, not a database or checkpoint file. Coordinator exposes compact index pages and real native-result references where available. Root retains bounded validated S-ID references, not unbounded raw observations. Missing pages or ambiguous links leave counts/attribution partial. Unknown controls are not proven vulnerabilities.

Optional Map is delegated by Coordinator and returns within-file check-order hints. Root supplies at most 12 relevant validated Surface hints to File Scanner. Root tracks later surface states (inventory_only, assigned, reviewed, investigated, verified) only when evidence links the same surface to the work. Inventory completeness and SEC coverage are reported separately. Failed or incomplete Inventory does not prevent otherwise available source scanning.

See [Inventory Coordinator](../src/skills/security-internal-inventory-coordinator/SKILL.md), [Inventory workflow](../src/references/root-inventory-workflow.md), [Inventory protocol](../src/schemas/surface-inventory.lines.md), [compact registry protocol](../src/schemas/inventory-coordinator-results.lines.md).

## 4. Context-bounded file scanning

![Physical ranges, fresh Finders and per-SEC continuation ledger](images/file-scanning.svg)

Scheduler selects one primary file and returns all groups (each with 1–4 SEC IDs owned by one specialist) and justified skips. Root executes the plan sequentially. File Scanner preflights physical EOF (including blanks and an unterminated final line), partitions the file into contiguous bounded ranges and launches fresh Finders. A single Scanner invocation has at most two Finder launch attempts and three new Investigator attempts, subject to remaining global budgets.

Source-reading agents have local limits: 25 paths/listing, 40 matches/search, 100 numbered physical lines/read, 8 KiB/source response, and 10 source read/search calls per fresh terminal agent. There is no cumulative source-byte budget. Reading another file as CONTEXT does not earn primary coverage, and SCOPE applies to both. See [source-reading rules](../src/references/source-reading.md).

File Scanner tracks accepted DONE/ASSESSED intervals per SEC and candidate outcomes. COMPLETE requires contiguous accepted coverage through real EOF, material dependencies and terminal candidate decisions. Otherwise return PARTIAL and a verified continuation or limit. Fresh agents receive minimal references, not previous raw transcripts. Focused goals can produce valid findings but never whole-file SEC receipts.

Root keeps one active file plan, deferred work, active order cursor and compact continuation references. After processing or deferring every group, Root advances the cursor and requests the next plan; EXHAUSTED requires actual end of scope and no deferred/unstarted work. Local failures defer affected work, not the entire scan.

See [File Scanner Skill](../src/skills/security-internal-file-scanner/SKILL.md), [Scanner result protocol](../src/schemas/file-scanner-results.lines.md), [Finder protocol](../src/schemas/finder-results.lines.md).

## 5. Evidence and independent verification

![Candidate discovery, investigation, independent verification and terminal outcomes](images/evidence-verification.svg)

Finder reports source-anchored hypotheses; an Investigator traces entry, actor, input, protections, sink and impact. Positive counterevidence against the entire claim can establish not_issue. A suspected flow requires a fresh independent Verifier, which reads source itself. Only a source-supported Verifier confirmation with impact and severity counts as a vulnerability. False positive also requires affirmative counterevidence.

Unresolved context or verification is not a refutation. File Scanner can delegate a bounded Inspector for a missing cross-file fact. Compact pending-candidate references can preserve the finder_candidate or investigator_suspected stage across fresh Scanner invocations in the same run. Root deduplicates distinct underlying root causes; a line or SEC match alone is insufficient.

All roles exchange project-relative `path:line[-endLine]` references rather than copying source. See [source locations](../src/references/source-locations.md), [evidence gates](../src/references/file-scanner-evidence.md), [Investigator protocol](../src/schemas/investigation.lines.md) and [Verifier protocol](../src/schemas/verification.lines.md).

## 6. Intermediate storage and lifetime

![Read-only inputs, temporary files, agent-local state, history and report](images/storage-and-lifecycle.svg)

| Artifact | Owner / consumer | Lifetime and medium |
| --- | --- | --- |
| Installed Skills, rules, references, schemas | Root and delegated roles | Read-only installed files |
| Target source | Authorized readers | Read-only project files |
| Priority work files, base.tsv and content.tsv | Root creates; Scheduler pages queue | Private temporary directory outside TARGET and plugin, current run only |
| Root coordination state | Root | Bounded run-local budgets, cursors, results, deferred references and surface transitions |
| Surface Registry | Coordinator; Root reads validated pages | Run-local logical index, accessible native result handles; not a file/database |
| SEC coverage ledger | File Scanner; Root receives compact results | Run-local accepted intervals and continuation references |
| Candidate state | File Scanner; Root retains accepted summaries | Run-local evidence references and highest validated stage |
| Native child results | Host; parents validate by actual handle | Available during the run subject to host access; no invented persistent store |
| findings.txt | Root | Optional persistent terminal candidate-review keys |
| reviewed-files.txt | Root writes; Scheduler consumes validated skips | Optional persistent whole-file SEC receipts |
| Final report | Root | Host session; optional explicit local OUTPUT |

Stateless runs never touch history. FullScan resets it once; IncrementalScan may reuse valid exact receipts without freshness checks. Root owns history I/O; Scheduler uses validated completed-pair history for skips. Terminal candidate outcomes and comprehensive COMPLETE checks are distinct write gates. Reports and history stay outside TARGET and installed plugin/cache.

No persistent task queue, source freshness database or durable range checkpoints exist. Missing or inaccessible state yields partial coverage, not invented completion. See [history workflow](../src/references/root-history-workflow.md), [usage](usage.md).

## Canonical technical references

- [74 SEC checks](../src/rules/security-code-audit-checklist.md) and [SEC-to-CWE mapping](../src/rules/sec-to-cwe.md)
- [Role Skills](../src/skills/), [specialist references](../src/roles/), [shared workflow references](../src/references/) and [compact line protocols](../src/schemas/)
- [Product intent](../.idd/intent/) and [engineering guardrails](../.idd/engineering/)

The diagrams explain the current architecture; the canonical Skills and contracts remain authoritative. Example paths, scores and ranges are illustrative.
