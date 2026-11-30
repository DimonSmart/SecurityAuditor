# Manual regression: GOAL=count is stop-only

SecurityAuditor is a declarative Codex workflow. These checks require a real Codex host with native generic subagents; schema-only role prompt evaluations cannot prove the parent orchestrator's selection behavior.

## Setup

Use the same installed plugin revision and test repository with multiple independently checkable security flows. Use the same TARGET, SCOPE, budgets, host and model configuration for each run and omit SCAN_MODE in both. Capture actual ordinary generic spawn-returned handles (`task_name` or ID; no UUID requirement), wait results and returned child contracts/provenance; inspect internal traces when exposed. Parents need neither hidden child transcripts nor source rereads. Each source-reading child must genuinely read numbered source within the shared local source limits and truthfully report END/MORE/DONE and limitations; Investigator and independent Verifier read source themselves. Label coverage **based on accepted child results**, distinguish independently observed reads and record unavailable traces as an observation limitation, not runtime BLOCKED. No target code execution or writes; no fabricated child results or passes.

## Case A — count must not change search

Run (in separate fresh Codex sessions):

```text
$security-scanner MODE=full TARGET=<fixture> SCOPE=<same-scope> MAX_WAVES=4 MAX_INVESTIGATIONS=12
$security-scanner MODE=full TARGET=<fixture> SCOPE=<same-scope> GOAL=count COUNT=10 MAX_WAVES=4 MAX_INVESTIGATIONS=12
```

Expectation: both use ordinary full-audit mapping, Finder categories, bounded scopes, SEC checks, candidate evidence gates, Investigator and Verifier routing. COUNT is not passed as a Finder quota, category filter or scope selection input. In the count run, if fewer than ten vulnerabilities are confirmed before the same finite budget/scope ends, report partial, with the same type of coverage limitations. Because LLM scheduling can be nondeterministic, inspect the task assignments and reasons rather than comparing literal traces byte-for-byte.

## Case B — count is an early stop

Use a fixture with a demonstrably confirmable issue and run `MODE=full GOAL=count COUNT=1`. After the first distinct `Verifier.status=confirmed`, record one finding, report `stop_reason=goal_reached`, and launch no further Finder or Investigator work. Do not falsely claim full-project coverage. Previously launched parallel Finder tasks may finish, but their responses must not lead to additional work.

## Case C — independent budget still applies

Use a fixture or budget where there can be no confirmation within `MAX_WAVES=1 MAX_INVESTIGATIONS=1`, comparing `MODE=full` with `MODE=full GOAL=count COUNT=1`. Both stop on the ordinary budget/scope condition with unexamined work documented; the count run does **not** assert it found one, and does not change categories or scope to chase a quick finding.

## Case D — count differs from focus goals

`GOAL=type TYPE=SEC-004 COUNT=1` may filter to the authentication Finder and SEC-004. `GOAL=count COUNT=1` may **not** copy that filter or any similar type-specific behavior.

When inspecting a run, capture TARGET, SCOPE, SCAN_MODE, budgets, actual Finder role/scope assignments, Investigators/Verifiers, confirmed counts and stop reason.
