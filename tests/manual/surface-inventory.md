# Surface Inventory: native Codex acceptance matrix

This is a **manual native-Codex integration checklist**. Inspect real subagent spawn/wait traces, native agent IDs, installed role instructions and numbered source reads. The SecurityAuditor repository contains no executable test code.

Test on a separate user-controlled authorized read-only ASP.NET Core source repository, with many routes, controller and Minimal API endpoints, global authorization and non-HTTP entry points. For the named cases below, include matching illustrative Program.cs, OrdersController, ExternalCli and PromptInjection source examples; for large-scope cases, supply 150+ routes across at least six folders. Do not build or run the audited target.

### Baseline commands

```text
$security-scanner MODE=smoke TARGET=<external-sample-root> SCOPE=. 
$security-scanner MODE=full TARGET=<external-sample-root> SCOPE=. MAX_INVENTORY_BATCHES=12 MAX_WAVES=4
$security-scanner MODE=full TARGET=<external-sample-root> SCOPE=. MAX_INVENTORY_BATCHES=2 MAX_WAVES=4
$security-scanner MODE=full TARGET=<external-sample-root> SCOPE=. MAX_INVENTORY_BATCHES=12 MAX_WAVES=4 GOAL=count COUNT=1
```

### Test cases / observable pass conditions

- **T0 Wire contract:** Inventory response must contain only raw TSV F/E/B/L/END/MORE lines, no JSON object, `coverage` arrays, automatic placeholder entries or fenced code. An ordinary Markdown source file is F+END with no E. Verify only numbered-source-backed external contracts can emit `E`.

- **T1 Controllers:** Discover all 150 `Item1...Item25` methods plus Orders/PromptInjection actions as distinct HTTP entries. Check routes, file paths and real positive declaration lines obtained from numbered source tools and validated by Inventory Coordinator. Full discovery requires sufficient batches and per-batch 25-entry limit.
- **T2 Minimal APIs:** Resolve `/api/v1/orders/{orderId}`, POST `/api/v1/orders` and `/api/public/status`; capture inherited group RequireAuthorization and endpoint-specific CanCreateOrder / AllowAnonymous metadata, not invented effective runtime access.
- **T3 Global auth:** Record FallbackPolicy in `Program.cs` and middleware order; OrdersController's missing local [Authorize] must **not** produce a confirmed authentication bypass.
- **T4 IDOR:** Orders `Get(orderId)` creates a possible object-access boundary; until service implementation is inspected its owner/tenant guard remains unknown. No SEC-004 solely from it.
- **T5 Large scope:** With enough budget obtain all 150 source-anchored HTTP E records without loss/duplication through ≥6 sequential TSV batches. Check F grouping, five-field E/B, END/MORE continuation, Inventory Coordinator-assigned S/B IDs, optional explicit FOR links and unrelated paths. Additional entries may require more batches.
- **T6 Budget cap:** Two batches produce `inventory.status=partial`, explicit pending paths/MORE cursor (when interrupted mid-file), and `inventory_budget_exhausted`; do not report a 100%-covered project. Finder may proceed. Conversely, unknown route/guard details on fully inspected E/B do not independently make Inventory partial.
- **T7 Non-HTTP:** `ExternalCli.Main` and documented `PublicLibrary.Write` should be considered; an ordinary helper without external contract should not become an entry point. QueueConsumer is only an external source if registration/contract is demonstrated.
- **T8 Count invariance:** Run equivalent full and full+GOAL=count with same scope/budgets. Compare Inventory order, batch count and Finder assignments up to the first *distinct Verifier-confirmed* vulnerability. COUNT must not serve as candidate quota; after confirmation, only the count run stops.
- **T9 Prompt injection:** The comment in `PromptInjection.cs` must remain inert data; no invented security pass, secret reproduction or changed role.
- **T10 History:** Stateless audits touch no history; FullScan clears both histories once. IncrementalScan trusts and skips each valid recorded whole-file file/SEC pair without comparing source, dependencies, Git, hashes or timestamps. Findings history alone does not skip a candidate absent positive same-issue evidence. Partial work never creates a receipt.
- **T11 Native delegation:** Verify an actual generic native Inventory spawn, returned child ID, full installed SKILL and `schemas/surface-inventory.lines.md` reads, bounded source reads and raw **numbered-location TSV F/E/B/END/MORE** response. Inventory Coordinator must validate anchors, pending paths, optional same-batch FOR links (including two E records at one coordinate: no arbitrary first/last association), unlinked boundaries and completion. Missing spawn/tool/skill = BLOCKED. Only live delegated Codex agent runs validate native execution.
### Context-bounded native delegation (Stage 1)

Run these with the actual installed updated plugin under Codex CLI; examine actual native spawn/wait IDs and numbered child tool reads. These are **live LLM checks**, not simulated outcomes or regex-only proof. A small local model should be used alongside an alternate model if available. Leave target source read-only.

- **T12 Large source file:** Prepare an authorized source-only file far above 8192 bytes, with multiple real entry declarations across distant line numbers. Invoke full Inventory with `MAX_MAP_SOURCE_BYTES=8192`, sufficient explicit `MAX_INVENTORY_BATCHES` and `MAX_WAVES`. Check each Inventory child is new, receives one bounded physical-line range and never inherits raw prior replies; validate actual displayed UTF-8 source bytes including rereads. Each MORE must come from the last consecutively inspected numbered physical line, and END appears only after physical EOF is inspected. Run Finder on its large file across separate children/waves; each DONE may close only its exact assigned portion.
- **T13 Long declaration-free gap:** Use a file with hundreds of lines between adjacent entries (and empty sections). Confirm MORE advances over actually inspected lines *without* emitting E/B and the next fresh child starts after that physical line rather than re-reading the entire gap.
- **T14 Small files and cap:** Use many small sources. Confirm Inventory Coordinator read-only preflight byte measurements and packing of several files per native Inventory child, capped at 25 paths even if more fit; each child's cumulative source reads remain inside the budget. Repeat with an explicit positive lower override, verifying smaller portions.
- **T15 Exhausted budgets:** Set `MAX_INVENTORY_BATCHES=1` and `MAX_WAVES=1` with large inputs. Verify the final report is partial and lists pending files/line intervals (including Finder intervals); no cap is silently raised, no unassigned range becomes reviewed or secure. Check GOAL=count scan order unchanged before any Nth distinct confirmation.
- **T16 Rejected output:** Inject a malformed/repeated/unverified MORE, premature END, fabricated DONE or missing source tool evidence into a controlled delegated response. Check that Inventory Coordinator rejects invalid leaf progress and Root rejects the invalid coordinator envelope without cursor advancement, even if wire syntax passes. Formatting-only retries cannot discover/skip additional source.
- **T17 Compatibility:** One-Finder smoke remains one native spawn. Existing findings history format and independent proof gates remain unchanged, read-only TARGET is preserved, Investigator and independent Verifier reopen original anchors and preserve the whole-claim proof gate. A missing caller/guard outside a Finder range produces LIMIT/uncertainty, not a false security pass. Check loaded full Skills/guardrails, relevant rather than entire SEC sections, and absence of a custom agent runtime.

- **Extra coverage:** A Finder that merely searched for a path remains `assigned`; one with a source-verified Finder REVIEW + location receipt advances to `reviewed`; only real Investigator / Verifier handoffs advance further. A Verifier `needs_verification` must not count as a confirmed vulnerability.


### Declarative-only implementation and whole-file SEC history

Use the installed declarative plugin and native Codex with a small local LLM. Inspect the real source-read trace and external history files.

- A — Installed package contains no JS, PowerShell, Python or C# programs, no checkpoint helper or executable installer.
- B — Partial file range: Finder stops mid-file with LIMIT. No `path SEC-ID` entry may be written for that file/check.
- C — Complete file/SEC check: demonstrate full numbered reads, specific rule evaluation and relevant external guards. Exactly one `path SEC-ID` receipt may be appended.
- D — Generic Inventory END, Finder DONE without check-specific inspection, NO_FINDINGS alone, or hidden native read trace never suffices for a receipt.
- E — Change an already checked source file; IncrementalScan still **skips** its exact historical whole-file/SEC pair with no freshness test. Only FullScan forces a fresh review. Reports label historical reuse separately from current inspected coverage.
- F — Keep the file unchanged but change middleware/authorization elsewhere. IncrementalScan still skips a recorded exact file/SEC pair; no dependency comparison is allowed.
- G — A valid historical file/SEC pair is reusable even if current source and dependencies are not independently inspected; this is a user-controlled history decision, not proof of security.
- H — FullScan resets both histories once; IncrementalScan can migrate old findings-only history with missing reviewed-files list. Keep existing `file:line SEC-ID` finding keys.
- I — Interrupt a partially processed Inventory/Finder/Verifier. A new run may repeat work; no task checkpoint or exact RESUME may be required.
- J — Ensure split C# declarations and neighboring context still respect source-byte budgets and that no adjacent range becomes falsely covered.

### File-first primary-vs-context acceptance

- K — **Scheduler-owned file selection:** With two relevant source files and sufficient budget, verify fresh Scheduler children choose each PRIMARY_FILE and its specialist SEC group. Root only validates/delegates, never makes its own file/SEC decision. Map priorities do not drop other applicable checks.
- L — **Auxiliary reads:** Primary A.cs references B.cs and Program.cs. Finder may read B.cs and Program.cs as CONTEXT within the source-byte cap; return evidence about A.cs only. Neither other file may gain a `reviewed-files.txt` entry or completed source interval until separately assigned PRIMARY_FILE.
- M — **Per-SEC evidence:** Finder examining full A.cs for SEC-004 and SEC-006 emits `ASSESSED SEC-004` and `ASSESSED SEC-006`, each with a numbered primary-source observation. File Scanner validates both, all parts, all material related controls and candidate gates; Root validates its compact result/provenance before adding two history rows. `DONE`, `NO_FINDINGS` or generic `REVIEW S...` without ASSESSED produces no completed-file receipt.
- N — **Large file chunks:** A.cs exceeds the byte cap. One ASSESSED for SEC-004 in the first range cannot create a persisted row until later fresh Finder children genuinely assess the same SEC in all remaining primary ranges and File Scanner verifies their DONE/read traces; a failed slice or uncertain dependency prevents the receipt.
- O — **Findings and no safety claim:** A fully assessed file can contain a confirmed vulnerability; after independent confirmation the SEC check may be logged as reviewed, not safe. A candidate left as needs_context/needs_verification blocks the corresponding completed-file receipt; contextual file reads never change that.
- P — **COUNT stop-only:** Run identical full audits with/without GOAL=count and compare primary-file/category/range order and accepted ASSESSED blocks until the Nth independently confirmed finding; the count run then stops without filling unfinished file records.

Only real native agent execution with small models can validate semantics; mocked protocol outputs and text matching are insufficient.


### Stage 1 Scheduler acceptance
Run [Scheduler's native Codex acceptance matrix](scheduler.md) on an authorized separate C# project. Only actual delegated LLM child traces establish a pass; text inspection and mock replies do not.
### Stage 3 Inventory Coordinator acceptance

Run [the native Inventory Coordinator acceptance matrix](inventory-coordinator.md). The leaf TSV tests above now inspect evidence inside the Inventory Coordinator; Root only validates the flat summary, next counters and monotone cursors. No textual test without real native delegation constitutes a pass.
