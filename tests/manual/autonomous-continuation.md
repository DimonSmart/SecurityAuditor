# Autonomous continuation and completeness — native acceptance plan

**NOT RUN by this documentation change.** These cases require an installed plugin from the exact revision under test, an explicitly authorized separate read-only TARGET and real native generic subagents. Do not mark a case PASS from static prompt/schema inspection. Record actual spawn-returned handles/results and, when exposed, source tool traces. Distinguish coverage based on accepted child results from independently observed source operations.

Use a target large enough that useful full-mode work cannot fit in one terminal source-reading agent. At least one primary source file should require more than 10 bounded source read/search calls to assess for an assigned SEC check, and the project should contain several eligible files/check groups so a stalled task cannot hide premature global termination.

Shared local source limits under test are: at most 25 paths/listing, 40 source-search matches/call, 100 numbered physical lines/read, 8 KiB rendered source text per source-bearing response and 10 source read/search calls total for one fresh terminal source-reading agent. Metadata-only operations and installed-instruction reads do not consume those 10 calls.

## Required scenarios

1. **Large-file continuation beyond one agent context.** Run MODE=full on a primary file that requires more than one Finder context. Verify the first child returns only validated bounded coverage plus the first unverified range. A fresh child resumes there without silently skipping a gap or redoing already accepted work merely to restart its allowance. Continuation from verified progress is not counted as a no-progress retry. CHECK COMPLETE is impossible until accepted DONE/ASSESSED intervals cover physical 1..EOF contiguously and all candidate gates are terminal.

2. **Partial or failed Inventory does not gate scanning.** Force an Inventory child or Coordinator task to return PARTIAL/BLOCKED after some accepted observations, or exhaust a deliberately small MAX_INVENTORY_BATCHES override. Verify accepted Inventory data remains usable as nonexclusive hints, but Root still invokes Scheduler/File Scanner and scans eligible source not present in Inventory. Inventory completeness and source-scan completeness are reported separately.

3. **Several local failures do not end the run.** Cause one scheduled file/SEC task to fail without progress. Verify at most one useful no-progress retry occurs; spawning another fresh agent does not reset the allowance. Then the pair is deferred/partial and another eligible file/check is scheduled. Repeat with a second unrelated local failure and verify useful work still continues.

4. **Scheduler continuation preserves unknown areas.** Cause a Scheduler enumeration/tool failure after a verified lexical cursor. A retry, if useful, starts from the last verified cursor and must not invent an AFTER value beyond unknown paths. If the task remains blocked, preserve the unenumerated area and continue any already known/deferred useful work. Never claim EXHAUSTED from a partial/truncated page.

5. **Independent global budgets.** Exercise each budget separately:
   - Exhaust Inventory batches while Finder/Investigation budget remains: source scanning continues.
   - Exhaust Finder waves after at least one candidate already exists: no new Finder discovery starts, but available investigation/independent verification of discovered candidates continues.
   - Exhaust Investigation credit while Finder budget remains: Finder may continue expanding source coverage and report new candidates as unconfirmed.
   Failed launches/no-progress retries consume the relevant budget. If an unavailable result makes actual usage unknowable, verify Root conservatively charges the allocation given to that task.

6. **History write/read failure is nonfatal.** With SCAN_MODE active, deny an allowed external history append or readback after at least one accepted result. Verify the accepted in-memory result remains in the current report, further history reuse/persistence is disabled as needed, no unconfirmed write is reported as saved, and source scanning continues. Corrupt/untrusted history must never justify a skip.

7. **Zero findings is not a stop condition.** Use a target/range where early Scanner work yields no candidate. Verify Root continues with subsequent eligible files/SEC groups until a legitimate completion condition is reached. The report must not equate no findings with safety.

8. **Partially malformed child result.** Produce a child result containing both independently valid contract records and an invalid/unverifiable record. Verify only records whose provenance and meaning can be independently validated are retained; the invalid portion earns no coverage/finding. Previously accepted work remains intact and the parent continues if useful work exists.

9. **Truthful termination and report.** At the end, require one factual stop reason: explicit goal reached; all available work complete; remaining work impossible within remaining budgets; explicit user stop; or a global technical barrier preventing all further useful progress. Before stopping, verify Root considered other work types. The report separately lists completed checks, partial checks, error-deferred checks, unexamined areas, valid history-skipped checks, confirmed vulnerabilities and unconfirmed candidates; reports actual global-budget use and remaining known work. If total eligible scope is not reliably known, no coverage percentage is emitted.

10. **GOAL=count remains stop-only.** Repeat a suitable run with GOAL=count COUNT=1. Before the first distinct independent confirmation, Scheduler/Finder selection and proof thresholds must match an equivalent ordinary full run. Immediately after the first distinct confirmation no new work is dispatched, and unfinished scope is reported. COUNT must not be used as Finder quota or category filter.

## Pass gate

The autonomous-continuation requirement passes only from a real native run that demonstrates useful work continuing beyond one terminal agent's local source-operation allowance and after at least one local failure or partial result. Static repository review can verify consistency of instructions/contracts but cannot satisfy this live gate.
