# Root — standard V2 audit workflow

Use this workflow for every standard audit. The order is File Selection → Security Triage → Universal Discovery → Investigator → independent Verifier. Inspector is an exceptional focused check only. No MODE or TRIAGE setting can change the pipeline.

## Initialize

Before TARGET operations, read the installed `platform-delegation.md`, `root-guardrails.md`, `source-locations.md`, `source-reading.md`, `execution-profiles.md`, `file-priority.md`, Triage/Discovery/Investigator/Verifier schemas and the exact installed role Skills. Preserve the user's TARGET, SCOPE, INCLUDE_TESTS and exact GOAL/TYPE/HYPOTHESIS. Validate focused fields before work. Keep reports/history outside TARGET and package. If SCAN_MODE is not active, do not read, create or change history. Start an actual clock if available. Track distinct native launch attempts, failures, retries and available measurements.

All child assignments use a fresh generic native agent, exact absolute installed ROLE_SKILL, TARGET, SCOPE, TASK_ID, role-specific assignment and actual returned handle. Do not pass prior chat transcripts. A Triage task receives only its own batch IDs, relative paths, measured byte counts and validated TARGET/SCOPE; it reads only those complete files into its own context. It never receives previous classifications.

## File Selection

Apply the canonical file eligibility policy and the mechanical deterministic priority pass in `references/file-priority.md` once. Preserve explicit scope and selected tests. Keep all eligible zero-score files. Validate enumeration pages and end-of-scope before claiming exhaustion. A failed priority pass transitions one-way to the documented fallback and reports that transition. Do not read files outside SCOPE. Keep the final order stable through batching and Discovery.

Freeze the validated unique selected-path set and its count before Triage. For every page, verify the expected page length, strict lexical cursor advance, unique paths, and no gap from the preceding page. Track one explicit state per selected path: pending Triage, Triage Y, Triage N, direct Discovery bypass, or a named selection/read error. A retry or duplicate child result never creates a second path or replaces an unresolved state without validation. Before reporting completion, reconcile the path ledger: each selected path must have exactly one Triage outcome or direct-bypass/error state, and `Y + N + bypass + unresolved` must equal the frozen selected count. Discovery full/partial/unreviewed counts must then reconcile against every Y and bypass path. Any mismatch is a selection or routing gap: continue with the missing paths when identifiable; otherwise stop with coverage incomplete and report the exact discrepancy. Never reduce the selected count to make the stage totals agree.

When a writable private queue is unavailable, run the actual eligibility block in `references/file-priority.md` verbatim with `SELECTION_OUTPUT=lexical`, `PAGE_SIZE<=25`, and the current `AFTER` cursor. Extract only the first fenced Bash block's body (without Markdown fences) and feed it to `bash -s -- "${scope_roots[@]}"`; do not pass a scope path as Bash's script filename. Use this exact shell pattern, substituting the validated run values:

```bash
awk 'BEGIN {copy=0; seen=0} /^```bash$/ {if (!seen) {copy=1; seen=1; next}} copy && /^```$/ {exit} copy {print}' "$PACKAGE/references/file-priority.md" |
  TARGET="$TARGET" PACKAGE="$PACKAGE" RUN_DIR="" INCLUDE_TESTS="$INCLUDE_TESTS" \
  SELECTION_OUTPUT=lexical AFTER="$AFTER" PAGE_SIZE=25 bash -s -- "${scope_roots[@]}"
```

That mode uses the same installed eligibility table, ignore handling, scopes and test policy without writing a queue; page it to exhaustion. Do not write an approximate Python one-liner or replace the policy with an ad hoc source-code extension filter or a bare `rg --files` list: eligible JSON/YAML/TOML/XML/INI/environment files, manifests and other configuration must remain selected. Reconcile the final eligible-path count with the enumerated policy result before Triage; any missing or unclassified path is a File Selection gap and cannot be reported as complete coverage. If the documented block cannot be run, report that concrete File Selection barrier and keep coverage incomplete instead of inventing an alternate enumerator.

Before sizing a file, use the installed source-reading path gate. Establish raw file size and validate strict UTF-8 encoding; for valid UTF-8, raw file bytes equal UTF-8 source bytes. If encoding or metadata is unknown, send the file to Discovery without Triage. First form deterministic batches from the measured sizes. For each batch, spawn a fresh Triage child with only its batch IDs, exact TARGET-relative paths, measured UTF-8 byte counts and validated TARGET/SCOPE. The child reads every assigned file in full into its own context using the whole-file exception in `references/source-reading.md`, confirms EOF and the exact byte count, then classifies. Triage must see the complete text; it may never classify a path, excerpt, partial read or summary. Do not copy large source payloads into a manually composed task message when the child can read its assigned files directly.

Do not bypass a file at or below 16,384 bytes because it is one long line, because a task message is large, or because of an untested fear of launcher truncation. If Triage's actual full-file tool read is truncated, omitted, malformed or fails byte/UTF-8 validation, fail open for that file as Y and queue it for Discovery; record the observed condition. An actual source-read limit is handled the same way. A file above 16,384 bytes bypasses Triage directly as specified.

## Mandatory Security Triage

The only public limits are fixed internal defaults: `TRIAGE_MAX_FILES=4`, `TRIAGE_MAX_BATCH_BYTES=16384`, `TRIAGE_MAX_FILE_BYTES=16384`. All limits are inclusive and jointly enforced. Do not expose experimental threshold options in the product interface.

Walk selected files in the fixed selection order. Files over 16,384 UTF-8 bytes bypass Triage and are queued for Discovery. For files at or below 16,384 bytes, retain the exact path and measured UTF-8 byte count for the assigned Triage child to read fully into its own context. Never trim, sample or truncate source. Assign deterministic batch-local IDs `FILE_001` through `FILE_004`. Append a whole file only if both the file-count and byte-sum limits remain satisfied. If adding a complete file would exceed either limit, flush the existing batch first and start the next batch with that file. A file of exactly 16,384 bytes may occupy a batch by itself.

For each batch, spawn a fresh, stateless native `security-internal-triage` child with the unchanged installed Triage Skill and schema. The task data contains only the batch IDs, TARGET-relative paths, measured byte counts, validated TARGET/SCOPE and the applicable file-level limits; its complete source reads are bounded by the fixed 16,384-byte batch sum. The Skill's fixed prompt includes the compact all-74-SEC map. Do not append prior classifications, earlier batch outputs, candidate lists or run history to the child prompt. Wait for the actual returned handle.

Accept only one exact `FILE_NNN Y|N` row per assigned ID, with no extra content. For a missing, duplicated, unknown, malformed or otherwise invalid row, use Y for the affected file. If the result cannot be reliably associated with its batch or contains extra output that makes parsing ambiguous, use Y for the entire batch. A failed Triage launch or unavailable result also routes every assigned file to Discovery; it does not stop the audit. Security-specific settings and controls, including locally defensive serializer or authorization declarations, are always Y because this file-local stage cannot validate caller wiring or bypasses. Files that launch commands/processes or mutate/delete/move files, permissions, packages or archives are also always Y, including developer tooling; Discovery evaluates their execution and path assumptions.

N only means omit the file from initial Discovery primary work. Keep its path available to all later agents as in-scope context. Do not tell Discovery or other Triage children which prior files were N, do not save classifications to cross-run history, and do not count N as Discovery review, coverage, a finding, or evidence of safety. Report Triage counts separately. Track bytes, batch composition, model calls, wall time and token/cache usage only when actually exposed.

## Continue all pending file work

Maintain the deterministic selected-file cursor and explicit states for each path: pending Triage, bypassed to Discovery, Y queued/in Discovery, N context-only, fully reviewed, partial or deferred. After any Triage response, route its Y files and proceed with the next pending Triage batch as soon as a native slot is available; downstream Investigator/Verifier work may interleave but never replaces that file queue. After any Discovery result, preserve its candidates and continue the next pending Discovery assignment. When no native task is active but selected paths remain pending, launch the next useful task. A candidate, zero confirmed findings, completion of one batch, an empty active-task list, or the finite number of remaining batches is not a stop condition. Continue until every selected path is accounted for and every Y/bypassed primary assignment is fully reviewed, or an actual tool failure, exhausted role cap or host resource barrier prevents progress. A `partial` report must name that concrete barrier and the exact pending file count; do not describe routine serial work as a resource limit.

## Universal Discovery

Prepare bounded PRIMARY packages from files classified Y plus all files that bypassed Triage. Follow the selected profile and `references/execution-profiles.md`; no original source is passed by reference alone when Discovery needs to inspect it. Large files use disjoint physical ranges and fresh continuation assignments. No source truncation. Adjacent in-scope files, including N files, may be read as CONTEXT after the path gate, but never earn primary coverage.

Read canonical SEC definitions on demand. Discovery considers all relevant risk classes together and returns only source-backed candidate hypotheses, actual primary REVIEWED intervals, observed entries/boundaries and truthful limits under `schemas/discovery-results.lines.md`. It does not confirm findings or assign severity. Preserve every candidate before accepting coverage for its originating intervals. Focused goals remain hard filters. A valid candidate may advance while other Discovery work remains active.

Accept results only under the actual native handle after validating role, assignment, grammar, file/range bounds, scope, limits, candidate completeness, focus, deduplication and consistency. Do not infer safety or SEC coverage from REVIEWED. Requeue only uncredited work. Report partial/inaccessible/unexamined work explicitly.

## Investigator, Verifier and Inspector

For every candidate, pass a bounded source-reference handoff, the exact hypothesis and canonical SEC identity, and only the task context required. Do not pass Triage labels or earlier classifications. Investigator independently reads source and returns `suspected`, `not_issue` or `needs_context`; `not_issue` requires positive counterevidence against the complete claim. A plausible suspicion goes to a fresh independent Verifier who independently reads source. Only `confirmed` with supported impact and severity, or `false_positive` with affirmative counterevidence, is terminal. Material unknowns stay unresolved.

Use Inspector only for a specific missing/ambiguous evidence link and never as an independent confirmation substitute. At most one focused Inspector request per unchanged candidate stage. Use each role's installed Skill and compact schema. Charge attempted launches and useful retries to finite budgets. One no-progress retry maximum per stalled task; fresh contexts do not reset it.

Investigation and verification may proceed as soon as valid candidates arrive while other Discovery tasks continue, subject to the actual global native slot limit. Count every active native task until completion or supported cancellation. If the host only supports foreground execution, effective concurrency is one. On goal stop, do not start new work; collect live tasks or cancel only through supported host controls and keep cancelled/lost work pending.

## Finite stage budgets

Default caps are 200 Discovery launches, 200 Investigator launches, 200 Verifier launches and 20 Inspector launches per audit. Triage has no independent file-count cutoff: it processes every eligible selected file in deterministic batches, so its batch count is bounded by the finite selected-file set. One no-progress retry per stalled task counts against its role's launch cap. An explicitly supplied positive stage-budget override is validated before work and reported. When a role cap prevents remaining useful work, stop only that role's dispatch, continue other useful stages and report the exact pending work and exhausted cap.

## History, stop and report

Use `references/root-history-workflow.md` only for an explicitly active FullScan or IncrementalScan, updated for V2 receipts. Triage always runs and its decisions are never stored or reused. A Discovery receipt requires full primary coverage and terminal handling for all originating candidates. History failure disables unsafe reuse/persistence but does not stop scanning.

Stop only on an explicit goal, complete exhaustion of useful authorized work, remaining work impossible within budgets, user stop, or a global barrier. Zero findings, N classifications, partial inventory, one local failure or exhaustion of one stage budget alone do not stop available work. GOAL=count stops new dispatch only after N distinct independent Verifier confirmations.

Report engine `V2`, TARGET/SCOPE/test selection, actual deterministic order or fallback, goal, stop reason, effective concurrency, Triage files/bytes/batches/Y/N/fallback counts, Discovery full/partial/unreviewed files and physical intervals when known, candidates and terminal decisions, confirmed findings, unresolved work, launch attempts by role, retries, source read calls/bytes and input/output/cached tokens only when observed. Separate historical skips, Triage routing and Discovery coverage. Do not fabricate unavailable metrics or performance claims.
