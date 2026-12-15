# Native regression: GOAL=count is stop-only

Run the same SecurityAuditor V2 package against an inert authorized target with multiple independently checkable security flows. Use the same TARGET, SCOPE, model, stage budgets and native slot cap in fresh sessions:

```text
$security-scanner TARGET=<fixture> SCOPE=src
$security-scanner TARGET=<fixture> SCOPE=src GOAL=count COUNT=10
```

Both runs use the same deterministic file selection, mandatory Triage, Universal Discovery and evidence gates. COUNT is not passed to Discovery as a candidate quota or type filter. Because LLM scheduling is nondeterministic, compare assignments, validated evidence and stop reasons rather than literal traces.

## Count as an early stop

Use a fixture with a demonstrably confirmable issue and request `GOAL=count COUNT=1`. After the first distinct independent Verifier confirmation, record one finding, report `goal_reached`, and start no additional work. Already active native tasks may be collected or safely cancelled through supported host controls. Do not claim whole-project coverage when work remains.

## Budget still applies

Use a scope that cannot reach a confirmation within its explicitly supplied finite stage budgets. Compare an ordinary audit with `GOAL=count COUNT=1`. Both must stop for the same actual resource/scope reason and disclose unexamined work; the count run cannot claim one finding or change search to chase a quick result.

## Focus remains separate

`GOAL=type TYPE=...` and `GOAL=hypothesis HYPOTHESIS=...` retain their exact hard filter through Discovery, Investigator and Verifier. `GOAL=count` does not inherit either filter. Focused work does not certify full-file or whole-project coverage.

Record TARGET/SCOPE, engine V2, model, native role handles, supported budgets, confirmations, stop reason, Discovery coverage and unavailable telemetry. Triage N is not coverage.
