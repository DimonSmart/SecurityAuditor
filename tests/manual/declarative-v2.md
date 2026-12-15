# V2 native acceptance

This document covers current product acceptance, not comparative architecture experiments. Historical A/B/C results and traces are archived under `docs/` and `tests/benchmark/`.

## Run

Use the built production package and an authorized inert target. Request the exact host-confirmed Luna model (`gpt-6-luna`) for Root and delegated agents. Set the host concurrency limit to eight where supported; record the effective native overlap and capacity. Keep the target read-only and use the same installed package for all agent roles.

Do not copy `tests/benchmark/ground-truth.json`, labels, or expected answers into the target or any model prompt. It is evaluator-only and may be used only after the audit to assess the output.

## Acceptance checks

1. The audit follows File Selection → Universal Discovery → Investigator → independent Verifier. Every selected primary file goes directly to Discovery; no Triage role, classification call, intermediate Y/N result, or Root approval round trip occurs.
2. Discovery analyzes its bounded primary source while reading it. The same source range is not reread solely for a preliminary classification. Large files use bounded disjoint ranges and continuations without truncation.
3. Root and child tasks use actual native handles, the exact Skills from the installed package, read-only tools, and assignments inside TARGET/SCOPE. Up to eight native tasks overlap when the host/model permit it.
4. Independently compare selected paths with the complete target manifest. Reconcile every path as fully reviewed, partial, deferred, or unreviewed. A Root counter or `coverage_complete` claim alone is insufficient.
5. Report Discovery coverage separately from candidate detection and independent verification. `FULL` requires complete primary source coverage, complete candidate accounting, and terminal handling for originating candidates. Unresolved candidates remain unresolved; they do not earn full receipts.
6. Only independently verified, source-supported findings count as confirmed. A detected seeded hypothesis is a candidate, not confirmed vulnerability recall. Keep Verifier proof thresholds unchanged.
7. Preserve the raw native event trace, final report, requested and effective model/concurrency, package fingerprint, measured tokens/timing when exposed, retries, protocol errors, and unavailable telemetry. Do not invent hidden measurements.

## Completion

The audit passes only when the agent pipeline finishes and file coverage is independently reconciled against the manifest. A technical interruption requires fixing the cause and repeating that same acceptance run. Partial coverage is reported as partial; it is never converted to complete coverage.
