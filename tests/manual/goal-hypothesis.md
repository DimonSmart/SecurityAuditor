# Native regression: focused hypothesis isolation

Use an authorized read-only target with two independently reachable file operations, one `GET` that reads a caller-provided path and one `DELETE` that deletes a caller-provided path. Use the installed V2 plugin, Luna when conducting benchmark acceptance, actual generic native agents and returned handles. Never execute the target or fabricate stage results.

Run separate fresh sessions with identical scope and finite budgets:

```text
$security-scanner TARGET=<fixture> SCOPE=src GOAL=hypothesis HYPOTHESIS="GET endpoint reads a user path without directory containment"
$security-scanner TARGET=<fixture> SCOPE=src GOAL=hypothesis HYPOTHESIS="DELETE endpoint deletes a user path without directory containment"
```

## Required observations

1. Root preserves the exact hypothesis through Discovery, Investigator and independent Verifier. Only the requested flow advances; the other endpoint may be context when in scope but does not produce an independent candidate or investigation.
2. A claim is confirmed only when the independent Verifier observes the full relevant actor/input/guard/sink/impact chain. A fixed path or positive containment check is a negative control.
3. Missing route evidence, unreadable callers, invalid anchors and out-of-scope dependencies remain unknown. They cannot establish reachability, counterevidence or confirmation.
4. Repeated SEC labels for one root cause are deduplicated. A candidate from a partial Discovery result may be investigated, but partial work does not become whole-file coverage.
5. A missing or malformed focus is rejected before unrelated delegation. A focused result cannot create a whole-file Discovery receipt.
6. `GOAL=count` remains unfocused and stop-only. It does not get the hypothesis filter or change candidate selection.

Record TARGET/SCOPE, model, role Skills and handles, exact focus, candidate and verifier outcomes, coverage and unresolved work. Mark unavailable host traces as unavailable; do not infer success from a narrative alone.
