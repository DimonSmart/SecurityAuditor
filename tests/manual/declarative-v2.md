# Declarative V2 — real native acceptance and comparison

Use an authorized read-only TARGET prepared from the inert benchmark corpus in tests/fixtures/declarative-v2. Never execute it. Build both packages with the development builder, register from absolute paths, restart each native host. Record host/version, model, context, permissions, native capacity, commit, corpus snapshot, machine and settings. Do not pass the answer key to audit agents.

## Baseline and comparison matrix

Baseline V1 must use the unchanged main commit c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4 (build/install from that revision). Compare the same snapshot/model/permissions, stateless history off, comparable actual source coverage; report V1 SEC coverage separately. Repeat with the same external wall-clock budget, stopping both at that limit and retaining partial results. Run at least A–G per size and host where available; repeat independent runs when feasible. Explicitly record unavailable scenarios, not simulated results.

| Run | MODE | PROFILE | MAX_PARALLEL_AGENTS |
| --- | --- | --- | --- |
| A | full | V1 | V1 |
| B | fast | standard | 1 |
| C | fast | standard | 2 |
| D | fast | standard | 4 |
| E | fast | standard | 8 |
| F | fast | small | 1 |
| G | fast | large | 1 |

Example: use the actual native scanner command with TARGET=<absolute authorized folder> MODE=fast PROFILE=standard MAX_PARALLEL_AGENTS=4. Set finite stage budgets sufficient for comparable coverage; keep actual attempts. On a constrained local model compare throughput as concurrency increases. Do not infer native parallelism from multiple launch messages: inspect overlapping real handles and completed results. Claude foreground fallback is valid but must be reported as effective concurrency 1; lack of real parallel evidence remains an unpassed concurrent acceptance criterion.

## Required scenario checklist

1. Both installed hosts accept fast, and smoke/discovery/full retain V1 routes. Capture actual native handles/role paths. No Scheduler/File Scanner/Inventory Coordinator in fast.
2. Multi-file package (at least two primary files) considers all relevant threat classes; integrated observed entry/boundary records, no mandatory inventory pass. Include zero-score files.
3. Force small read limits with a long inert source file (including blank and unterminated lines); validate actual contiguous partial REVIEWED and fresh continuation of remaining range, never a repeated accepted prefix or a context-only receipt. Repeat with large profile.
4. Force a missing/malformed result or denied source read; affected work remains partial and other useful tasks run. Check stage budgets independently and retry at most once without progress. Do not fabricate responses or simulate native agents.
5. On a host supporting concurrency, capture overlapping Discovery and Investigator, then independent Verifier before all Discovery completes. Global active count never exceeds configured slots. If only sequential available, record limitation rather than claim parallel success.
6. Count=1 and count=3 stop immediately after distinct confirmed roots, no new launches; cancelled work stays pending; no duplicate count or history count. TYPE exact SQL injection excludes other query subtypes. Hypothesis direct candidate respects exact scope, missing caller evidence is inconclusive rather than refuted. Confirmations require real independent Verifier and supported severity.
7. With authorized external history paths, run FullScan then IncrementalScan, check separate V1/fast receipts and no mixing. Force unresolved candidate with insufficient investigation budget; its primary file must be revisited on next incremental scan. Focused scan must not write or reuse broad receipts. Validate history readback and stateless default.
8. Explicit narrow SCOPE, symlink escape and out-of-scope guard: no outside reads, unknown guard not treated absent, no target writes/build/run or plugin changes. Compare target snapshot before/after. Do not expose source secrets in handoffs.
9. Verify all result types, including negative decisions, no per-SEC coverage inferred from REVIEWED; observed inventory completeness separate. Record actual metrics and stop reason. Use both candidate-level and confirmed-level recall/precision. Review newly found issues independently rather than counting them as false positives by default.

## Metrics
For every run record total duration, time to first candidate and first confirmed, agent launch attempts by role (including V1 coordinators), Discovery/Investigation/Verification attempts, source read calls and bytes, input/output tokens, retries, confirmed findings, unresolved candidates, actual source coverage, V1 SEC receipts separately and observed violations. Use unavailable for unexposed metrics. Record TP/FN/FP separately at Discovery and confirmation, with root-cause matching and independent adjudication. Recall=TP/(TP+FN); precision=TP/(TP+FP); undefined denominator is unavailable. Compare medians where repeated. Targets: medium >=10x wall speedup, sequential V2 >=5x, >=90% fewer agent calls, <=5 percentage-point recall loss, no material precision loss, zero scope breaches, confirmations without Verifier or false coverage. Analyze any new critical miss separately. Report coordination token reduction where measurable. No claim of success based on launch-count estimates alone.
