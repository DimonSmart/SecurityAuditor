# Full audit

Before Inventory, Root follows `references/file-priority.md` once. Keep only the accepted queue reference, count and cursor, or ORDER lexical on failure. This mechanical operation does not create an agent or select SEC checks.

Then attempt **Inventory Coordinator**, delegated as a genuine fresh generic `security-internal-inventory-coordinator` child with installed absolute ROLE_SKILL, TARGET/SCOPE, TASK_ID, remaining global Inventory budget (default total 100), the previously established attempt count and the bounded BATCH_SLOTS for this task. Root follows the compact `references/root-inventory-workflow.md` handoff and validates only `schemas/inventory-coordinator-results.lines.md`, actual child identity, budgets, scope, page/ID provenance and summary consistency. For fully available index pages reconcile UNRESOLVED_CONTROLS with their explicit unknown/requires_review control states across both entries and boundaries; never treat zero boundaries as zero unknown controls. The Coordinator owns source-file enumeration, slices, fresh Inventory children, numbered source traces, MORE/END, E/B dedup, FOR, Surface registration and optional native Map. **Never** directly spawn Inventory/Map from Root or read their source traces, raw E/B lists or TARGET code for coordinator validation. Accept truthful `complete|partial|blocked`; any accepted Inventory data may guide Scheduler work, but partial/blocked Inventory or unavailable Map does not prevent Scheduler/File Scanner scanning when that path remains available. Pass Map priorities only as within-file check-order hints, never file reordering, exclusions or new SEC categories; GOAL=count still changes stopping only. For large scopes use fresh Coordinator continuations, bounded verified state and paginated index references; when old ID pages cannot be checked or retained, report Inventory partial rather than fabricated complete, then continue source scanning without relying on unavailable Inventory identities.

## Scheduler handoff (one complete file plan)

After the Inventory attempt, ask a fresh generic `security-internal-scheduler`
for the next file plan. Read `references/scheduler-plan.md` in full before
accepting or executing its PLAN / GROUP / SKIP / END contract. Scheduler alone
chooses the file, ordered groups and exclusions. Root validates all 74 SEC IDs,
specialist ownership, focus, history evidence, native provenance and path/cursor
bounds, never invents or fills a plan. The fixed queue determines file order;
Inventory/Map can guide group order only. Valid exact IncrementalScan skips
retain their meaning without freshness checks.

Pass original TARGET/SCOPE, ORDER priority with QUEUE_FILE/QUEUE_COUNT/QUEUE_AFTER
(initially 0), or ORDER lexical with optional AFTER. Always use the exact field
`FINDER_SLOTS n` (remaining current-wave slots, 0–2), plus `HAS_DEFERRED yes|no`;
do not rename it to REMAINING_FINDER_SLOTS or substitute the global slot total.
If the current wave is exhausted but another wave is allowed by MAX_WAVES,
open that wave before requesting new source work.
Planning includes all groups even when this invocation has only one Finder slot.
The final enumeration check may use FINDER_SLOTS 0; zero never proves exhaustion.
A PLAN has POSITION only for priority order. Root retains the
accepted plan for that file and executes its groups sequentially without
intermediate Scheduler calls. Do not send CURRENT/DONE_CHECKS to Scheduler.
Scheduler CONTINUE is only pagination progress; advance its validated cursor and
request another page. After processing the entire plan, Root advances the cursor
to the planned file under `references/scheduler-plan.md` and releases the plan.
No persistent or project-wide file × SEC queue.

Keep HAS_DEFERRED yes while unresolved file/check work remains. EXHAUSTED needs
the actual enumeration end and no deferred/unstarted work, not just END in a
PLAN. Malformed plans follow the single formatting correction/defer rule in the
plan reference. A local failure must not discard other available groups/files.
On Scheduler FALLBACK, apply the one-way lexical restart in
`references/file-priority.md`. Preserve accepted findings, deferred assignments
and available completed-check references; priority failure never means coverage.

## File Scanner handoff (file lifecycle only)

For each next GROUP in the accepted Scheduler PLAN, spawn exactly one fresh generic `security-internal-file-scanner` with absolute installed ROLE_SKILL and a **single** scheduled PRIMARY_FILE. Provide only:

```text
ROLE security-internal-file-scanner
ROLE_SKILL /absolute/installed/skills/security-internal-file-scanner/SKILL.md
TARGET /absolute/project
SCOPE src
TASK_ID unique-native-task
PRIMARY_FILE src/AuthService.cs
CHECKS SEC-004 SEC-006
FINDER_ROLE security-internal-authentication
FINDER_SLOTS 2
INVESTIGATION_SLOTS 3
GOAL=none
```

Use real absolute values in a live handoff, not example strings. **Always** append `GOAL=none|count|type|hypothesis` with its actual parsed value. For `GOAL=type` also append the exact validated `TYPE=...`. For `GOAL=hypothesis` also append the exact validated `HYPOTHESIS=...` and optional `TYPE=...`. These are **hard restrictions**, not optional hints. Before spawning validate required focused fields and values are present and unchanged from the user request; missing/mismatched fields mean BLOCKED, never an unfiltered scan. `GOAL=none|count` has no vulnerability focus; COUNT is stop-only. Optionally append very short Coordinator-verified Inventory/Map hints, `STOP_AFTER_CONFIRMED` (remaining count-to-stop only), and `CONTINUE` plus `PENDING_CANDIDATE SEC-XXX path:line | stage=finder_candidate|investigator_suspected; concise evidence refs` **only from a previously accepted File Scanner result in this same run**. Never send previous raw results or full child transcripts. A file too large for one child's local read/search allowance is still one scheduled PRIMARY_FILE; **File Scanner** preflights it, plans exact numbered RANGES, spawns Finders, validates the actual returned native Finder results and their assigned range/ASSESSED coverage and runs the entire Finder → Investigator → independent Verifier candidate lifecycle. Root **never** makes the range plan, reads source to judge candidates, repairs ASSESSED, reruns proofs or spawns Investigator/Verifier for full-mode findings.

Budget accounting preserves the existing wave semantics: `MAX_WAVES` is the finite Finder-wave budget and each started wave offers at most two Finder launch attempts. Failed Finder launch/retry attempts consume a slot in that wave and a started no-progress wave still consumes wave credit. `MAX_INVESTIGATIONS` accounts Investigator launch attempts, including failed attempts. Limit allocated FINDER_SLOTS to available slots in the current wave (≤2) and INVESTIGATION_SLOTS to at most three or the remaining global investigation credit, whichever is smaller. Pass zero when none remain. File Scanner returns partial when work exceeds these slots. Require `USED FINDERS n` and `USED INVESTIGATIONS n` from the actual child and validate reported counts against allocated slots and returned statuses, corroborating native child counts when exposed. Failed launches/no-progress retries consume the corresponding global credit. If an unavailable File Scanner result prevents establishing actual use, conservatively charge the slots allocated to that task. A missing actual File Scanner result or failed required delegation returns BLOCKED and no completed source claims; lack of its internal child transcript alone does not. No investigation quota or Finder priority is derived from COUNT.

## Accept result; persist/report; resume

Only accept the actual File Scanner's `schemas/file-scanner-results.lines.md` flat result:

```text
FILE src/AuthService.cs
EOF 150
CHECK SEC-004 COMPLETE
CHECK SEC-006 PARTIAL
OUTCOME SEC-004 confirmed high src/AuthService.cs:42 | Source-backed root cause and decisive entry/input/sink references
CONTINUE SEC-006 src/AuthService.cs:101 | First unverified primary line
LIMIT SEC-006 unresolved policy dependency
USED FINDERS 2
USED INVESTIGATIONS 1
END partial
```

The example is grammar only, not evidence of a real vulnerability. Root validates native provenance/installed role, exact scheduled file/CHECKS and path bounds, SEC ownership, format, status consistency, allowed budgets and reported SURFACE IDs. For `GOAL=type|hypothesis` require the matching `FOCUS type|hypothesis` acknowledgment in the Scanner result and disallow `CHECK COMPLETE`, unrelated OUTCOMEs and unrelated SURFACE promotions. A missing/wrong acknowledgment or out-of-goal result is a protocol failure: credit no findings, coverage or history from that result and report BLOCKED/partial. `GOAL=none|count` must not include FOCUS. Validate Scanner EOF against physical file metadata from the shared recipe before crediting COMPLETE/history; do not use nonblank counts. Reject affected outcomes/COMPLETE with evidence outside SCOPE. If result provenance is missing or counters contradict allocation/status, **do not credit** COMPLETE/confirmed; record BLOCKED/partial. Accept consistent nested counters and source-backed decisions from the actual File Scanner result; do not demand its hidden tool transcript. For comprehensive `GOAL=none|count` CHECK COMPLETE, File Scanner—not Root—has validated the full primary-file numbered reads, DONE/ASSESSED and candidate gates. For focused `GOAL=type|hypothesis`, an accepted source-backed FINDING/REVIEW may produce an independently verified OUTCOME **without Finder DONE/ASSESSED**; those are range/SEC coverage receipts, not prerequisites for a focused candidate decision. Root validates the FOCUS acknowledgment and Scanner's OUTCOME provenance, never upgrades focused CHECK PARTIAL to COMPLETE or rejects a supported focused OUTCOME solely for missing coverage receipts. File Scanner still validates dependencies, positive not_issue and independent Verifier proof; Root does not perform a redundant source review. Root must not inspect full file source or raw Finder tool outputs for substantive candidate judgment.

Only under `GOAL=none|count`, for each accepted CHECK COMPLETE mark that file/SEC completed for this run and, with active SCAN_MODE and writable history, append `PRIMARY_FILE SEC-XXX` to reviewed-files.txt and **read it back**. `GOAL=type|hypothesis` never earns a whole-file/SEC receipt: require each CHECK PARTIAL with an explicit goal-limited LIMIT even when its bounded candidate has a terminal outcome; do not retry solely to convert that partial check into full SEC coverage. PARTIAL never produces a receipt; bounded source CONTINUE and pending candidate anchors stay **only in current run**. For each accepted terminal OUTCOME (`confirmed`, `not_issue`, `false_positive`), record short supported root-cause/coordinate information, append canonical `path:line SEC-ID` finding-review history when enabled and read back; unresolved `needs_context`/`needs_verification` remain partial and never create history. Detailed conditional history rules are only in `references/root-history-workflow.md`. Invalid Scanner data earns no affected coverage/finding. A history validation/write/readback failure disables unsafe history reuse/persistence for the run, never claims saved progress, and does not stop otherwise available scanning; follow `references/root-history-workflow.md`. Candidate findings may be terminal even when that SEC's file scan is PARTIAL.

For each group dispatched from the accepted Scheduler plan, find only **validated accessible Coordinator S-IDs for its PRIMARY_FILE**, and forward up to 12 short `SURFACE_HINT Snnnn path:line | kind | distinguishing entry` records (and concise matching boundary/control hints) to File Scanner. An entry may share a declaration line with others: retain method/route/symbol, do not identify it solely by coordinates. Do not change Scheduler's file/check selection or supply full Inventory lists. For a focused goal omit plainly irrelevant Surface hints (e.g. DELETE for a GET-file-read hypothesis). Uncertain relevant entry hints may be passed but never broaden focus or earn REVIEW without in-goal evidence. Credit `assigned` only for an actual forwarded ID under that file's accepted SEC assignment, never from unrelated file/context proximity. Update `reviewed/investigated/verified` only from accepted Scanner `SURFACE` records with a known ID in a **validated Coordinator index page** and source-backed Finder REVIEW plus the same candidate's real Investigator/Verifier handoff as applicable. Retain only highest proven state; no inferred state from shared file/SEC/sink/line, a whole-file SEC receipt or unrelated Verifier. `verified` is a review stage, not proof that a flaw exists or that code is safe. A supported OUTCOME without a validated S-ID stays accepted but **unattributed**; report the missing association/attribution cap separately, without fabricated state counts. Root does not read Inventory source to resolve IDs.

After each accepted File Scanner result, update only its proven per-SEC completion and pending/deferred references. Resume unfinished checks of that group when useful, then advance to the next stored GROUP under `references/scheduler-plan.md`. Do not recall Scheduler between groups, even with a one-file SCOPE. After all groups have been processed or deferred, advance the accepted file cursor and request the next plan with original SCOPE. A scope_exhausted report still requires the actual final Scheduler EXHAUSTED and no unresolved work. After File Scanner returns, request the next available work unless the bounded hypothesis has been independently confirmed or positively refuted, a verified new confirmed count reached GOAL, or no remaining useful operation can run within the remaining global budgets. If Finder credit is exhausted, continue accepted pending candidate investigation/verification without new Finder work. Such continuation reuses the exact prior Scheduler-selected PRIMARY_FILE/CHECKS/ROLE and compact verified PENDING_CANDIDATE stage; it does not require a new Scheduler plan and may invoke a fresh File Scanner with `FINDER_SLOTS 0` solely to advance that already accepted candidate. If Investigation credit is exhausted but Finder credit remains, continue source coverage and retain new candidates explicitly unconfirmed rather than discarding them. A focused terminal outcome resolves only that bounded goal, not a full SEC; its deliberate goal-limited PARTIAL is not a reason to rerun for whole-rule completion. If it returned a **new** verified contiguous prefix, meaningful evidence or new COMPLETE, a **fresh** File Scanner may resume that unfinished SEC with only concise verified current-run reference; never pass old transcripts. If repeating a task yields no additional line coverage, accepted evidence or COMPLETE, allow at most one no-progress retry when useful, then defer that SEC for this pass and advance to further available files. Starting a fresh agent does not reset the retry allowance. A fresh continuation from verified progress is not a retry. On finishing accessible files, an earlier deferred pair can be reopened with its original file/role/check assignment and minimal run-local state if budget remains; never cycle a known unchanged failure indefinitely or mark it DONE. No stored range checkpoint, code engine or global task queue.

## Confirmation, global deduplication and stop

Count **only** new, unique, *Verifier*-confirmed root causes from accepted File Scanner OUTCOMEs. Root compares small source anchors, underlying cause and entry/input/sink/impact summary, **never** merely SEC ID, same method or line. If two reports are too ambiguous to merge, delegate one bounded source-anchored comparison to a fresh generic `security-internal-inspector`; if unresolved, preserve uncertainty and do not assert they are identical. Do not rerun per-file verification as Root. For GOAL=count COUNT=N stop dispatching new work **immediately** after the Nth distinct confirmation (including within a File Scanner's output); pass STOP_AFTER_CONFIRMED to Scanner to avoid processing extra candidates after its own threshold. Already-running children may finish. COUNT changes **only the stop**, not Scheduler order, Finder check groups, search rigor, scope or proof threshold.

`GOAL=type TYPE=... [COUNT=N]` restricts to a canonical SEC or unambiguous named weakness/CWE subtype. SQL Injection is narrower than all query injection cases under SEC-015. Validate mapping before spawning; never silently broaden TYPE. `GOAL=hypothesis HYPOTHESIS=...` checks one concrete bounded claim, optionally TYPE; only positive counterevidence may yield refuted, a missing candidate in partial scan is inconclusive. Preserve exact focused claim through Scheduler → File Scanner → Finder and relevant Investigator/Verifier; unrelated flows observed as CONTEXT never become separate findings or consume investigation slots. An omitted GOAL uses normal full audit with same selection and finite budgets as count run before early stopping. COUNT is not a Finder result quota. Default stop reasons: `goal_reached`, `hypothesis_refuted`, `inconclusive`, `scope_exhausted`, `budget_limited`, `blocked`, `user_stopped`, `invalid_goal`. `blocked` is reserved for a global technical obstacle that prevents any further useful progress; child BLOCKED/PARTIAL/LIMIT alone is not sufficient. Incomplete COUNT is reported as partial, never padded.

## Full report

Full report includes priority=ready|fallback and any fallback reason/revisited work, then presents Inventory completeness separately from source-scan completeness and includes actual mode/scan_mode, target/scope/goal/optional TYPE/COUNT, spawned task count, verified distinct confirmed findings (canonical coordinate, SEC, severity, realistic impact and root cause), accepted terminal negatives, unconfirmed candidates, unresolved needs_context/needs_verification, completed checks, partial checks, error-deferred checks, history-skipped checks, unexamined scope, used/remaining global budgets, remaining known work and the factual reason stopped. Include Coordinator-validated Map priorities/limitations and mandatory Inventory Surface coverage: inventory.status=complete|partial|blocked, used/max batches, distinct entries by kind (HTTP separately), boundaries/control unknowns, counts in mutually exclusive states `inventory_only|assigned|reviewed|investigated|verified`, reviewed_total=sum(last three), pending paths/ranges, ambiguous E↔B associations and truthful lower bounds when incomplete or index pages/state attribution are inaccessible. No 100% claim from incomplete Inventory or unknown total source scope; when the denominator is not reliable, report known counts/limits instead of a synthetic percentage. Distinguish past history skips from scanned work. Active SCAN_MODE report includes counts specified by `references/root-history-workflow.md`. No finding is not proof of safety.
