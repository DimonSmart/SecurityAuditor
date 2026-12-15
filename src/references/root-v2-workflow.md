# Root — standard V2 audit workflow

Use this workflow for every standard audit. The order is File Selection → Universal Discovery → Investigator → independent Verifier. Inspector is an exceptional focused check only. V2 is the only audit algorithm.

## Initialize

Before TARGET operations, read the installed `platform-delegation.md`, `root-guardrails.md`, `source-locations.md`, `source-reading.md`, `execution-profiles.md`, `file-priority.md`, Discovery/Investigator/Verifier schemas and the exact installed role Skills. Preserve the user's TARGET, SCOPE, INCLUDE_TESTS and exact GOAL/TYPE/HYPOTHESIS. Validate focused fields before work. Keep reports/history outside TARGET and package. If SCAN_MODE is not active, do not read, create or change history. Start an actual clock if available. Track distinct native launch attempts, failures, retries and available measurements.

All child assignments use a fresh generic native agent, exact absolute installed ROLE_SKILL, TARGET, SCOPE, TASK_ID, role-specific assignment and actual returned handle. Do not pass prior chat transcripts. Discovery receives bounded primary source assignments, not classifications or summaries that replace source.

## File Selection

Apply the canonical file eligibility policy and the mechanical deterministic priority pass in `references/file-priority.md` once. Preserve explicit scope and selected tests. Keep all eligible zero-score files. Validate enumeration pages and end-of-scope before claiming exhaustion. A failed priority pass transitions one-way to the documented fallback and reports that transition. Do not read files outside SCOPE. Keep the final order stable through batching and Discovery.

Freeze the validated unique selected-path set and its count before Discovery. For every page, verify the expected page length, strict lexical cursor advance, unique paths, and no gap from the preceding page. Track one explicit state per selected path: pending Discovery, fully reviewed, partial, deferred or a named selection/read error. A retry or duplicate child result never creates a second path or replaces an unresolved state without validation. Before reporting completion, reconcile Discovery full/partial/unreviewed/deferred counts against the frozen selected set and any explicitly eligible historical receipt. Any mismatch is a selection or review gap: continue with missing paths when identifiable; otherwise stop with coverage incomplete and report the exact discrepancy. Never reduce the selected count to make stage totals agree.

When a writable private queue is unavailable, run the actual eligibility block in `references/file-priority.md` verbatim with `SELECTION_OUTPUT=lexical`, `PAGE_SIZE<=25`, and the current `AFTER` cursor. Extract only the first fenced Bash block's body (without Markdown fences) and feed it to `bash -s -- "${scope_roots[@]}"`; do not pass a scope path as Bash's script filename. Use this exact shell pattern, substituting the validated run values:

```bash
awk 'BEGIN {copy=0; seen=0} /^```bash$/ {if (!seen) {copy=1; seen=1; next}} copy && /^```$/ {exit} copy {print}' "$PACKAGE/references/file-priority.md" |
  TARGET="$TARGET" PACKAGE="$PACKAGE" RUN_DIR="" INCLUDE_TESTS="$INCLUDE_TESTS" \
  SELECTION_OUTPUT=lexical AFTER="$AFTER" PAGE_SIZE=25 bash -s -- "${scope_roots[@]}"
```

That mode uses the same installed eligibility table, ignore handling, scopes and test policy without writing a queue; page it to exhaustion. Do not replace the policy with an ad hoc source-code extension filter or a bare `rg --files` list: eligible manifests and configuration must remain selected. Reconcile the final eligible-path count with the enumerated policy result before Discovery. Any missing or unclassified path is a File Selection gap and cannot be reported as complete coverage. If the documented block cannot be run, report that concrete File Selection barrier and keep coverage incomplete instead of inventing an alternate enumerator.

## Universal Discovery

Every selected file is assigned directly to Universal Discovery; no separate classifier or pre-analysis gate can suppress primary review. Prepare bounded PRIMARY packages from the stable selected-file order. Follow `references/execution-profiles.md`; no original source is passed by reference alone when Discovery needs to inspect it. Large files use disjoint physical ranges and fresh continuation assignments. No source truncation. Adjacent in-scope files may be read as CONTEXT after the path gate, but never earn primary coverage.

Discovery considers all relevant risk classes together, reads canonical SEC definitions on demand, and returns only source-backed candidate hypotheses, actual primary REVIEWED intervals, observed entries/boundaries and truthful limits under `schemas/discovery-results.lines.md`. It does not confirm findings or assign severity. Preserve every candidate before accepting coverage for its originating intervals. Focused goals remain hard filters.

Accept results only under the actual native handle after validating role, assignment, grammar, file/range bounds, scope, limits, candidate completeness, focus, deduplication and consistency. Do not infer safety or SEC coverage from REVIEWED. Requeue only uncredited work. Report partial/inaccessible/unexamined work explicitly. Discovery reads each primary source slice once and analyzes it in that task; do not repeat a source read solely for an initial pre-analysis pass.

## Investigator, Verifier and Inspector

For every candidate, pass a bounded source-reference handoff, the exact hypothesis and canonical SEC identity, and only the task context required. Investigator independently reads source and returns `suspected`, `not_issue` or `needs_context`; `not_issue` requires positive counterevidence against the entire candidate. A plausible suspicion goes to a fresh independent Verifier who independently reads source. Only `confirmed` with supported impact and severity, or `false_positive` with affirmative counterevidence, is terminal. Material unknowns stay unresolved.

Do not count an originating PRIMARY file as `FULL` while any candidate from it is unresolved or lacks a valid terminal decision. Mark that file partial/deferred and keep whole-scope coverage incomplete even if every source line was read.

Use Inspector only for a specific missing/ambiguous evidence link and never as an independent confirmation substitute. At most one focused Inspector request per unchanged candidate stage. Use each role's installed Skill and compact schema. Charge attempted launches and useful retries to finite budgets. One no-progress retry maximum per stalled task; fresh contexts do not reset it.

Investigation and verification may proceed as soon as valid candidates arrive while other Discovery tasks continue, subject to the actual global native slot limit. Count every active native task until completion or supported cancellation. Default to at most eight concurrent agents, capped by the host/model's reported capacity and any valid explicit `MAX_PARALLEL_AGENTS`. If the host only supports foreground execution, effective concurrency is one. On goal stop, do not start new work; collect live tasks or cancel only through supported host controls and keep cancelled/lost work pending.

## Finite stage budgets

Default caps are 200 Discovery launches, 200 Investigator launches, 200 Verifier launches and 20 Inspector launches per audit. One no-progress retry per stalled task counts against its role's launch cap. An explicitly supplied positive stage-budget override is validated before work and reported. When a role cap prevents remaining useful work, stop only that role's dispatch, continue other useful stages and report the exact pending work and exhausted cap.

## History, stop and report

Use `references/root-history-workflow.md` only for an explicitly active FullScan or IncrementalScan, updated for V2 receipts. A Discovery receipt requires full primary coverage and terminal handling for all originating candidates. History failure disables unsafe reuse/persistence but does not stop scanning.

Stop only on an explicit goal, complete exhaustion of useful authorized work, remaining work impossible within budgets, user stop, or a global barrier. Zero findings is never itself a stop condition. GOAL=count stops new dispatch only after N distinct independent Verifier confirmations.

Report engine `V2`, TARGET/SCOPE/test selection, actual deterministic order or fallback, goal, stop reason, effective concurrency, Discovery full/partial/unreviewed files and physical intervals when known, candidates and terminal decisions, confirmed findings, unresolved work, launch attempts by role, retries, source read calls/bytes and input/output/cached tokens only when observed. Separate historical skips from current Discovery coverage. Do not fabricate unavailable metrics or performance claims.
