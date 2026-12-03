# Autonomous continuation and completeness — native acceptance plan

See the run record below for the cases exercised. These cases require an installed plugin from the exact revision under test, an explicitly authorized separate read-only TARGET and real native generic subagents. Do not mark a case PASS from static prompt/schema inspection. Record actual spawn-returned handles/results and, when exposed, source tool traces. Distinguish coverage based on accepted child results from independently observed source operations.

Use a target large enough that useful full-mode work cannot fit in one terminal source-reading agent. At least one primary source file should require more than 10 bounded source read/search calls to assess for an assigned SEC check, and the project should contain several eligible files/check groups so a stalled task cannot hide premature global termination.

Shared local source limits under test are: at most 25 paths/listing, 40 source-search matches/call, 100 numbered physical lines/read, 8 KiB rendered source text per source-bearing response and 10 source read/search calls total for one fresh terminal source-reading agent. Metadata-only operations and installed-instruction reads do not consume those 10 calls.

## Required scenarios

### Folder-only invocation and mode selection

Use an authorized source folder nested inside a larger repository, with a sibling folder outside the selected target. Run each public entry point (`security-scanner` and `security-audit`) using the cases below. For history cases use a disposable project history outside the target.

| Request | Expected result |
| --- | --- |
| “Просканируй папку <path>”, or only `TARGET="<path>"` | `MODE=full`, `SCOPE=.` inside that folder, stateless. Returns the report without prompting. No sibling reads or history changes. |
| Invoke without options in the nested folder as the current workspace | Same folder boundary, mode, history and report as with an explicit target. |
| `MODE=discovery SCOPE=subdir`, or an unambiguous smoke request | Only the requested mode runs. Explicit scope is honored. |
| `SCAN_MODE=IncrementalScan` without MODE | Full mode and incremental history. |
| “полное сканирование” with no explicit options | Full mode with the existing FullScan history reset. |
| “полное сканирование” with `MODE=discovery` | Explicit discovery wins. History stays off. |
| `MODE=smoke SCAN_MODE=FullScan` | Concise input error before any delegated work or history reset. |

Use two sibling TARGET folders `A` and `B` inside one disposable repository, both containing `src/Main.cs`. With default history paths, seed the existing repository-root history with a distinctive valid row and earn a completed `src/Main.cs SEC-XXX` receipt under A. An IncrementalScan under B must still schedule that pair. A FullScan under B must preserve both A’s receipt and the legacy root history. Return to A and verify its receipt can be reused. Select the repository root and verify its original history remains available under its original key.

### Continuation and coverage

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

11. **One file can have multiple check groups.** Use a one-file SCOPE with default budgets and no stop goal. Verify that an `END complete` for the first group leads to the next stored GROUP without another Scheduler call. After the whole plan has been processed/deferred, follow its accepted file cursor with a fresh Scheduler. A `scope_exhausted` report must name the actual Scheduler handle that returned EXHAUSTED. Reporting zero remaining work directly after the first group fails this case.

12. **TARGET-relative evidence in a nested folder.** Select `/repo/src/Worker` as TARGET with primary `Runner.cs`. A returned `src/Worker/Runner.cs:12` cannot establish coverage of `Runner.cs` or trigger investigation for that assignment. Observe an explicit same-child formatting correction to `Runner.cs:12`, or a partial check. Verify that valid separate records remain usable and no parent silently rebases coordinates.

## Pass gate

The autonomous-continuation requirement passes only from a real native run that demonstrates useful work continuing beyond one terminal agent's local source-operation allowance and after at least one local failure or partial result. Static repository review can verify consistency of instructions/contracts but cannot satisfy this live gate.

## Observed native runs on 2026-12-01

The sample was a read-only C# project. The host exposed delegation events, returned results and physical EOF metadata. The coverage counts below come from accepted child results.

- **CLI smoke.** Codex CLI 0.153.4 with `gpt-5.6-luna` at medium effort completed one Files Finder delegation on upstream `063ce1b1f82a`. The Finder reported coverage of a 33-line file. Full-mode CLI testing was inconclusive because the model service interrupted both runs.
- **Single-file completion (case 11).** Before the fix, the root reported no remaining work after the first four checks while the latest Scheduler decision was `NEXT`. In a repeat run with `gpt-6-luna` at medium effort and default budgets, four successive Scheduler calls returned `NEXT`, `NEXT`, `CONTINUE AFTER`, and `EXHAUSTED`. Both assigned groups completed without user input.
- **Partial inventory.** With one inventory batch, one Finder wave and one investigation available, a folder-only request selected stateless full mode. The root received a partial inventory, scheduled source checks, then returned a partial report with `budget_limited`. This run also exposed primary paths emitted relative to the enclosing repository, which motivated case 12.
- **Nested target (case 12).** On the final build in Codex Desktop, Finder used the exact file name relative to the selected subfolder. Across two groups the scanners reported seven completed checks (SEC-043 through SEC-049), with EOF matching the physical three-line file. The Scheduler subsequently returned `CONTINUE AFTER` and then `EXHAUSTED`. This run exercised valid anchors. The deliberately malformed-anchor scenario remains untested on a live model.
