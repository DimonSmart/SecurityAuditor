# Declarative V2 evaluation

Architecture A, Universal Discovery without Triage, is the approved V2 product pipeline. The [historical comparison report](declarative-v2-integrated-triage-experiment.md) retains the prior A/B/C measurements, limitations and raw-trace references. Candidate detection is not confirmed vulnerability recall; those experiments set no release performance threshold.

## Final native acceptance

The production Codex package completed a read-only Luna audit on 2026-12-15 using the existing Medium corpus: `gpt-6-luna`, Codex CLI, concurrency 8, 250 manifest files. The process exited successfully and routing reconciled exactly: the saved selection trace contains 250 unique in-scope paths, and an independent filesystem inventory matches all 250 manifest entries with no missing, extra or symlink paths.

The truthful coverage result is **239 FULL, 11 PARTIAL, 0 unreviewed**. Seven unresolved candidates originated in those 11 files, so they remain partial even though their source lines were read. Root reported `coverage_complete=false`; the post-run candidate-to-path check found no unresolved candidate marked FULL. The harness therefore records `pipeline_completed=true` but `comparison_eligible=false`: this is a completed run with incomplete security coverage, not a full-coverage audit.

Eight distinct candidates were returned. One SEC-004 order-ownership disclosure was independently confirmed at low severity; six candidates reached Verifier and remain `needs_verification`, and one remains at Investigator `needs_context`. The post-hoc evaluator matched the candidate set to all seven seeded hypothesis IDs, but it does not issue Recall or vulnerability-recall scores for an incomplete-coverage run. One confirmation is not 7/7 confirmed vulnerabilities. Verifier requirements were not changed.

Post-hoc matching identifies the workflow state-transition candidate under SEC-010, the canonical business-process rule; it remains at `needs_context`. The general Discovery taxonomy guidance corrected the prior adjacent authorization-category label without asserting that the candidate is confirmed.

| Acceptance metric | Result |
|---|---:|
| Elapsed time | 826.2 s |
| Agent launches | 41: Discovery 25, Investigator 9, Verifier 7, Inspector 0 |
| Input tokens | 5,072,225 (cached 4,966,331; uncached 105,894) |
| Output tokens, including reasoning | 39,470 (reasoning 17,228) |
| Triage launches / files | 0 / not applicable |
| Discovery files | 239 FULL, 11 PARTIAL, 0 unreviewed |
| Candidate outcomes | 1 confirmed, 0 false-positive, 7 unresolved |
| Routing | 250/250 manifest paths; complete |
| Retries / launch failures / protocol errors | 1 / 0 / 0 |
| Effective concurrency | 8 |
| Source reads and repeated reads | Not exposed by Codex telemetry |

The 11 partial paths are `AdminController.cs`, `AdminService.cs`, `ExportController.cs`, `FetchController.cs`, `FilesController.cs`, `OrderRepository.cs`, `OrdersController.cs`, `SupportController.cs`, `WorkflowController.cs`, `WorkflowPolicy.cs`, and `WorkflowService.cs`. The inert corpus lacks a reachable application host for the unresolved routes, so their impact remains unknown. The final Root instruction now explicitly prevents a candidate-origin file from receiving FULL while its candidate has no terminal decision. This generalizes the observed reporting defect without changing proof thresholds or tailoring the prompt to a fixture.

The final JSONL result is [final-v2-luna-p8-release.jsonl](../tests/benchmark/results/final-v2-luna-p8-release.jsonl); its [raw native event trace](../tests/benchmark/results/final-v2-luna-p8-release-v2-no-triage-p8-20261215T124718358939Z.events.jsonl) and stderr sidecar are retained beside it. Two earlier diagnostic attempts and their traces are also retained but are not scored as acceptance results: [the first result](../tests/benchmark/results/final-v2-luna-p8.jsonl) exposed a no-Triage ledger/selection-parser mismatch; [the second result](../tests/benchmark/results/final-v2-luna-p8-coverage-diagnostic.jsonl) was initially marked eligible by the older harness, but independent candidate-to-path reconciliation exposed the unresolved-candidate/FULL inconsistency corrected in the final run.
