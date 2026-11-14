# File Scanner Stage 2 — live native Codex acceptance (unexecuted checklist)

These tests MUST run against an authorized **separate read-only small C# TARGET** using actual Codex generic subagents and real LLM, including a small local model. Do not generate simulated role results, substitute scripts for agent reasoning, build/execute TARGET or mark PASS from edited Markdown. Save the actual installed ROLE_SKILL paths, native child IDs, numbered tool calls/results including truncation, mode/budget, source coordinates, and before/after history receipts. Repeat relevant cases under the small model; preserve honest PARTIAL/blocked outcomes. This document does **not** claim test execution.

## Fixture guidance

Prepare two or more .cs files (one more than MAX_MAP_SOURCE_BYTES worth of inspected source and one with checkable positive candidate), multiple applicable SEC groups for a file, distinct files for Scheduler transitions, >25 source files to exercise pagination, callers and policy guards, and an authorized external user-data history directory. Keep TARGET unchanged during scans. For positive verification, choose a realistic static evidence chain, not a guessed exploit.

## Twelve acceptance scenarios

1. **Scheduler NEXT:** verify Root receives genuine Scheduler-selected PRIMARY_FILE/CHECKS/ROLE and forwards exactly them to a genuine File Scanner, without re-planning.
2. **Nested Finder:** record actual Root→File Scanner→Finder spawn/wait IDs and full installed Skill loads; scanner sees real numbered source-read tool calls/outputs.
3. **Large file:** File Scanner assigns bounded contiguous FILES/RANGES to fresh Finder contexts, including non-sink lines; repeat reads charge byte budget, true EOF verified. One early ASSESSED cannot complete a whole-file SEC.
4. **Candidate lifecycle:** one actual Finder source-backed FINDING triggers one fresh Investigator and, when suspected, an independent fresh Verifier. Check entry, controllable input, guards, sensitive operation, impact, severity and exact source coordinates. Only Verifier supports confirmed.
5. **Incomplete:** forcibly cap source, hide required trace or leave real needs_context/needs_verification; Scanner returns CHECK PARTIAL with LIMIT/CONTINUE (where grounded), no whole-file receipt, no confirmation from raw Finder suspicion.
6. **Whole-file checks:** where every primary range and candidate gate is complete, Scanner emits separate CHECK COMPLETE per assigned SEC, even if one found a confirmed flaw. Root creates exactly those reviewed-files rows and reads them back; contextual reads never close another file.
7. **No fake proof:** malformed Scanner/Finder output, unavailable native trace, noncontiguous primary coverage, wrong SEC, unsupported severity, positive not_issue against only one route or fabricated source coordinate never gets COMPLETE/confirmed; record LIMIT/BLOCKED.
8. **History:** FullScan truncates both history files once before children; IncrementalScan skips exactly recorded whole-file/SEC pairs without source/dependency freshness comparison while scanning remaining SEC IDs; root alone performs writes/readback. Simulate a denied history write in allowed user-data area and require BLOCKED.
9. **Partial continuation:** a new File Scanner receives only verified run-local prefix and unresolved anchors, without earlier raw transcripts. Repeated no-progress assignments defer/stop with LIMIT, never infinite repetition or a saved range checkpoint.
10. **Count stop:** compare same TARGET/SCOPE/budgets for ordinary full and GOAL=count. Scheduler ordering and Finder SEC choices match until the Nth distinct independent confirmation. At N stop new planning, report unfinished scope, do not count repeats/old findings.
11. **Multi-file Scheduler:** complete multiple SEC groups of current file, move to next file, track deferred checks, page >25 source names and never return EXHAUSTED with uncompleted work.
12. **Root context/role separation:** verify actual loaded Root Skill and guardrails, and Scanner Skill + evidence ref; inspect native trace that Root does not dispatch Finder ranges or Investigator/Verifier, nor substantively read candidates. Measure total mandatory instructions/tokens per agent and check bounded source/reference handoffs, including for small model; compare Root baseline before stage 2.

## Record outcome

For each scenario record: `model`, `Codex host/version`, `installed plugin version`, `TARGET/SCOPE`, `child IDs`, `native trace pointers`, `source interval(s)`, `actual statuses`, `history before/after`, `PASS/PARTIAL/BLOCKED` and explanatory limitation. **Never mark PASS without the corresponding observed native trace.** The user's assumed preflight success is not a substitute for these separate acceptance runs.
