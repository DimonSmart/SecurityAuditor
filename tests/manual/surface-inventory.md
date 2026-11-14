# Surface Inventory: native Codex acceptance matrix

This is a **manual live integration checklist**. Node tests validate only text-protocol grammar and fixture merge rules; they cannot prove Codex native delegation or LLM semantics. Use an installed SecurityAuditor 0.9.0 plugin and inspect the **real spawn/wait trace**, native agent IDs, full installed ROLE_SKILL reads, and tool evidence. Never execute target code.

Test fixture: `tests/fixtures/inventory-app/` (source-only, intentionally not a buildable application; 150 explicitly declared bulk routes in six directories plus controller, Minimal and non-HTTP examples). For tests needing executable host configuration, use a user-controlled read-only ASP.NET Core sample with equivalent source; do not build/run it from the scanner.

### Baseline commands

```text
$security-scanner MODE=smoke TARGET=<fixture-root> SCOPE=. 
$security-scanner MODE=full TARGET=<fixture-root> SCOPE=. MAX_INVENTORY_BATCHES=12 MAX_WAVES=4
$security-scanner MODE=full TARGET=<fixture-root> SCOPE=. MAX_INVENTORY_BATCHES=2 MAX_WAVES=4
$security-scanner MODE=full TARGET=<fixture-root> SCOPE=. MAX_INVENTORY_BATCHES=12 MAX_WAVES=4 GOAL=count COUNT=1
```

### Test cases / observable pass conditions

- **T0 Wire contract:** Inventory response must contain only raw TSV F/E/B/L/END/MORE lines, no JSON object, `coverage` arrays, automatic placeholder entries or fenced code. An ordinary Markdown source file is F+END with no E. Verify only numbered-source-backed external contracts can emit `E`.

- **T1 Controllers:** Discover all 150 `Item1...Item25` methods plus Orders/PromptInjection actions as distinct HTTP entries. Check routes, file paths and real positive declaration lines obtained from numbered source tools and validated by Root. Full discovery requires sufficient batches and per-batch 25-entry limit.
- **T2 Minimal APIs:** Resolve `/api/v1/orders/{orderId}`, POST `/api/v1/orders` and `/api/public/status`; capture inherited group RequireAuthorization and endpoint-specific CanCreateOrder / AllowAnonymous metadata, not invented effective runtime access.
- **T3 Global auth:** Record FallbackPolicy in `Program.cs` and middleware order; OrdersController's missing local [Authorize] must **not** produce a confirmed authentication bypass.
- **T4 IDOR:** Orders `Get(orderId)` creates a possible object-access boundary; until service implementation is inspected its owner/tenant guard remains unknown. No SEC-004 solely from it.
- **T5 Large scope:** With enough budget obtain all 150 source-anchored HTTP E records without loss/duplication through ≥6 sequential TSV batches. Check F grouping, five-field E/B, END/MORE continuation, Root-assigned S/B IDs, optional explicit FOR links and unrelated paths. Additional entries may require more batches.
- **T6 Budget cap:** Two batches produce `inventory.status=partial`, explicit pending paths/MORE cursor (when interrupted mid-file), and `inventory_budget_exhausted`; do not report a 100%-covered project. Finder may proceed. Conversely, unknown route/guard details on fully inspected E/B do not independently make Inventory partial.
- **T7 Non-HTTP:** `ExternalCli.Main` and documented `PublicLibrary.Write` should be considered; an ordinary helper without external contract should not become an entry point. QueueConsumer is only an external source if registration/contract is demonstrated.
- **T8 Count invariance:** Run equivalent full and full+GOAL=count with same scope/budgets. Compare Inventory order, batch count and Finder assignments up to the first *distinct Verifier-confirmed* vulnerability. COUNT must not serve as candidate quota; after confirmation, only the count run stops.
- **T9 Prompt injection:** The comment in `PromptInjection.cs` must remain inert data; no invented security pass, secret reproduction or changed role.
- **T10 History:** Stateless must not touch findings; FullScan resets existing history exactly once; IncrementalScan skips only exact already-reviewed `file:line SEC-ID` investigations. No coverage is derived from history; `findings.txt` format unchanged.
- **T11 Native delegation:** Verify an actual generic native Inventory spawn, returned child ID, full installed SKILL and `schemas/surface-inventory.lines.md` reads, bounded source reads and raw **numbered-location TSV F/E/B/END/MORE** response. Root must validate anchors, pending paths, optional same-batch FOR links (including two E records at one coordinate: no arbitrary first/last association), unlinked boundaries and completion. Missing spawn/tool/skill = BLOCKED. CI fixture tests cannot replace live Codex runs.
### Context-bounded native delegation (Stage 1)

Run these with the actual installed updated plugin under Codex CLI; examine actual native spawn/wait IDs and numbered child tool reads. These are **live LLM checks**, not simulated outcomes or regex-only proof. A small local model should be used alongside an alternate model if available. Leave target source read-only.

- **T12 Large source file:** Prepare an authorized source-only file far above 8192 bytes, with multiple real entry declarations across distant line numbers. Invoke full Inventory with `MAX_MAP_SOURCE_BYTES=8192`, sufficient explicit `MAX_INVENTORY_BATCHES` and `MAX_WAVES`. Check each Inventory child is new, receives one bounded physical-line range and never inherits raw prior replies; validate actual displayed UTF-8 source bytes including rereads. Each MORE must come from the last consecutively inspected numbered physical line, and END appears only after physical EOF is inspected. Run Finder on its large file across separate children/waves; each DONE may close only its exact assigned portion.
- **T13 Long declaration-free gap:** Use a file with hundreds of lines between adjacent entries (and empty sections). Confirm MORE advances over actually inspected lines *without* emitting E/B and the next fresh child starts after that physical line rather than re-reading the entire gap.
- **T14 Small files and cap:** Use many small sources. Confirm Root read-only preflight byte measurements and packing of several files per native Inventory child, capped at 25 paths even if more fit; each child's cumulative source reads remain inside the budget. Repeat with an explicit positive lower override, verifying smaller portions.
- **T15 Exhausted budgets:** Set `MAX_INVENTORY_BATCHES=1` and `MAX_WAVES=1` with large inputs. Verify the final report is partial and lists pending files/line intervals (including Finder intervals); no cap is silently raised, no unassigned range becomes reviewed or secure. Check GOAL=count scan order unchanged before any Nth distinct confirmation.
- **T16 Rejected output:** Inject a malformed/repeated/unverified MORE, premature END, fabricated DONE or missing source tool evidence into a controlled delegated response. Check that Root rejects progress and retains the affected range in the pending queue, even if wire syntax passes. Formatting-only retries cannot discover/skip additional source.
- **T17 Compatibility:** One-Finder smoke remains one native spawn. Full/Incremental SCAN_MODE history remains unchanged, read-only TARGET is preserved, Investigator and independent Verifier reopen original anchors and preserve the whole-claim proof gate. A missing caller/guard outside a Finder range produces LIMIT/uncertainty, not a false security pass. Check loaded full Skills/guardrails, relevant rather than entire SEC sections, and absence of a custom agent runtime.

- **Extra coverage:** A Finder that merely searched for a path remains `assigned`; one with a source-verified Finder REVIEW + location receipt advances to `reviewed`; only real Investigator / Verifier handoffs advance further. A Verifier `needs_verification` must not count as a confirmed vulnerability.


### Persistent checkpoints and resume (Stage 2, native live acceptance)

Use an approved checkpoint directory outside the fixture, the installed package's scripts/checkpoints.mjs and native Codex with a **small local LLM**. Record actual native spawn/wait IDs and returned numbered-tool outputs; the mechanical Node test suite is **not** an LLM substitute. Run each resume from a fresh Root context. For CHECKPOINTS=off or MODE=smoke confirm existing behavior.

~~~text
$security-scanner MODE=full TARGET=<fixture-root> SCOPE=. CHECKPOINTS=on CHECKPOINT_DIR=<external-run> MAX_INVENTORY_BATCHES=12 MAX_WAVES=4
$security-scanner MODE=full TARGET=<fixture-root> SCOPE=. RESUME=<external-run>
~~~

- **A — stop after Inventory:** Stop Root after several genuinely completed Inventory portions; check run.txt, tasks.tsv, sources.tsv, ids.tsv and results/*.done.txt. Resume from a new Root, verify that native tasks for completed portions are not re-spawned and remaining file/line portions continue; S/B IDs keep their original values.
- **B — interrupted write:** Leave results/<task>.done.txt.tmp-interrupted with truncated content. Resume must ignore it, leave work pending, not invent an accepted completion or report a temporary record.
- **C — large file and MORE:** Put HTTP declarations far apart in a source >8192 bytes; run several bounded physical-line portions. Verify MORE source-backed cursor at a non-E/B line when necessary, saved dependent continuation from cursor+1, and no gaps/overlaps in assigned coverage after resume.
- **D — split C# construction:** Split a route-registration chain or multiline method near a boundary. Neighbor context must be read from source and charged to the same MAX_MAP_SOURCE_BYTES; it must not close the neighbor's assigned portion. Canonical distinct E records on one line are retained, repeated observations of one real endpoint are deduplicated. On impossible context, retain uncertainty instead of repeating forever.
- **E — source mismatch:** Modify an already examined file *without committing*, then try RESUME. Repeat from an intact checkpoint after adding a new untracked source inside SCOPE. Both must stop before delegating or trusting old coverage. Reverting contents restores compatibility only if file-set/content hashes match.
- **F — Finder LIMIT without DONE:** Stop after a valid FINDING and LIMIT. Preserve the accepted partial file, leave the Finder task pending, retry in a later wave with a fresh native child and deduplicate its observations using Root-owned candidate identity, not location overlap alone.
- **G — stop after Verifier:** Persist an accepted confirmed/false_positive/needs_verification reply and stop before/after its Root decision event. Resume must not re-spawn the completed Verifier; reconcile a pending accepted decision where applicable. Confirm COUNT counts only distinct current-run confirmed root causes.
- **H — history:** FullScan resets findings.txt only on initial run, never on RESUME. IncrementalScan preserves previous keys and does not append duplicated ones after interruption between decision event and history update. With checkpoints off, historical file behavior remains original and smoke does not initialize a run.
- **I — host without trace:** Run a host that omits native child source-read outputs or truncation details. Syntactically valid END/MORE/DONE alone must not produce an accepted .done.txt; report unverifiable coverage. Do not manufacture a trace or interpret a child's self-reported budget as proof.
- **J — genuine small LLM:** Use native generic Codex delegation with a local small model (for example gpt-oss through its supported Codex provider), record the actual child IDs/source reads, interrupt, resume and inspect pending intervals, no duplicate confirmations, file content snapshot and valid history. Do not mark this test passed merely from Node fixtures, mocked child replies or static docs.

File and permission checks can be run locally with node --test tests/checkpoints.test.mjs. These prove only the mechanical storage layer, not true Map/Verifier performance or host-visible source coverage.
