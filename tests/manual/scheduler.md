# Scheduler: native Codex acceptance (stage 1)

Run the installed declarative SecurityAuditor against an authorized, separate, read-only C# project using **real native generic Codex subagents**. The sample must contain two relevant source files, one file larger than MAX_MAP_SOURCE_BYTES, a checkable candidate and enough paths for filename pagination. Capture actual spawn/wait agent IDs, ROLE_SKILL paths, numbered source-read traces, and the external per-project history before and after. Do not run, build or edit TARGET. Do not simulate LLM outputs.

1. **FullScan:** MODE=full SCAN_MODE=FullScan truncates both history files once before any child is spawned.
2. **Scheduler:** Observe a fresh security-internal-scheduler child returning exactly one NEXT FILE/CHECKS/ROLE. Verify that Root delegates precisely this file, specialist ROLE and SEC group to File Scanner, without its own file selection.
3. **Finder:** One real specialist Finder assesses several related assigned SEC checks. Source-backed ASSESSED blocks exist independently for each completed check, and DONE is accepted only for observed numbered primary source reads.
4. **Receipts:** Every complete PRIMARY_FILE + SEC-ID creates one reviewed-files.txt line only after **all** primary ranges, material related context and candidate Investigator/Verifier gates are complete. A confirmed vulnerability does not prohibit a review receipt. Source reads of other files as CONTEXT do not earn receipts.
5. **IncrementalScan:** Rerun with saved valid pairs. Scheduler skips exactly those pairs without comparing source, dependencies, rules, hashes, Git diff or timestamps; an unrecorded different SEC in the same file remains eligible.
6. **Incomplete work:** Remove just one pair from history; verify it can be scheduled again. Stop a Finder mid-file, hide a trace or leave one candidate needs_context/needs_verification: no receipt is written and the check remains unfinished and eligible.
7. **Large file:** Inspect contiguous fresh per-range Finder tasks. Every necessary range including non-sink portions must be assessed; one ASSESSED in the first slice cannot complete the entire file. Check source-byte cap and actual read trace.
8. **Enumeration:** With more than 25 paths, Scheduler pages filename-only searches with new contexts and uses CONTINUE/AFTER. EXHAUSTED requires proven end of scope and no deferred/uncompleted check, never a partial page or a cap.
9. **Budget:** With MAX_WAVES/INVESTIGATIONS exhausted, the report lists incomplete known file/SEC tasks and unenumerated scope, using LIMIT/partial status rather than an invented EXHAUSTED. Missing native spawn/wait, required skill or dependable history returns BLOCKED.
10. **Proof and COUNT:** Inspect real independent Investigator and Verifier child traces, unchanged findings.txt key semantics and whole-claim counterevidence for accepted not_issue. With or without GOAL=count, Scheduler selection and Finder ordering must be unchanged until the Nth distinct confirmation, after which the count run stops.

Record observed task identifiers, loaded installed file paths, source intervals, concrete history changes and any unmet pass condition. Reading text or mock parsing alone does not constitute native delegation acceptance.

## Stage-1 continuation regression (live native agents only)

Run on the same authorized real C# project, not mocked protocols. The following are additional required observations; keep the actual agent IDs, tool traces and limits.

11. **Several groups in one file:** after one COMPLETE group, pass CURRENT with DONE_CHECKS for exactly those SEC IDs; the next NEXT stays on that file for remaining applicable groups, even when they belong to another specialist.
12. **Transition:** when all applicable groups are COMPLETE, Scheduler returns CONTINUE/AFTER=current file; the next fresh Scheduler chooses the next eligible lexical file. No eligible file may be skipped.
13. **Deferred and no-progress:** an incomplete group stays outside DONE_CHECKS. A repeated assignment without new source intervals, evidence or completed SEC checks is postponed with DEFERRED_CHECKS, and the run advances to another file if possible. HAS_DEFERRED yes prevents EXHAUSTED at end of enumeration; exhaust existing budgets and report LIMIT/partial, never a receipt.
14. **More than 25 files:** observe native filename enumeration in pages no larger than 25 with a CONTINUE/AFTER cursor, including one page containing no applicable files; EXHAUSTED only after proven scope end and no deferred pair.
15. **Partially populated IncrementalScan history:** past exact file/SEC rows are skipped without freshness checks; unrecorded SEC IDs in the same file remain selectable; malformed history returns BLOCKED.

Do not mark these scenarios passed merely because the textual contract has been changed. Stage-2 full scans now use File Scanner, so record the actual nested Finder children and trace visibility as specified in `tests/manual/file-scanner.md`; this document is not a test result.
