# SecurityAuditor Declarative V2 benchmark results

> Historical benchmark record. The current approved product pipeline is Universal Discovery without Triage (architecture A); this report describes earlier experiments and is retained for decision rationale only.

## Environment and model

- Date: 2026-12-14 to 2026-12-15 (final report after Experiments A, B and C).
- Host: Codex CLI 0.167.1, Python 3.14.7, macOS 27.2.1 on Apple Silicon arm64; authenticated with ChatGPT.
- Requested/confirmed model ID: `gpt-6-luna`. The host model list and Codex CLI model catalog both expose this exact ID. The harness stops if the CLI catalog lacks it; it never substitutes a model.
- Benchmark invocation: fresh ephemeral Codex CLI sessions, read-only sandbox, no command approvals, generic native agents, maximum depth 4. Every tested audit invocation requests Luna for Root; child agents inherit the Root model with user config disabled, `agents.default_subagent_model="gpt-6-luna"`, and no role-specific model overrides. This inheritance behavior is documented in the [Codex subagents guide](https://learn.chatgpt.com/docs/agent-configuration/subagents).
- Historical V1 baseline: `c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4`.
- Test target: generated inert source corpus only. No target build, execution, deployment, network call or write is permitted.

Architecture follows the owner's later decisions in [PR #15](https://github.com/DimonSmart/SecurityAuditor/pull/15): V2 is the sole normal pipeline with mandatory Triage and no public mode switch ([2026-12-14 decision](https://github.com/DimonSmart/SecurityAuditor/pull/15#issuecomment-7713260830)); the final internal Triage limits supersede the earlier 8 KiB proposal ([final limits](https://github.com/DimonSmart/SecurityAuditor/pull/15#issuecomment-7713370544)). The earlier PR acceptance note explicitly left native and comparative measurements open ([initial DoD audit](https://github.com/DimonSmart/SecurityAuditor/pull/15#issuecomment-7708389230)).

## Method

The harness in `tests/benchmark/harness.py` launches Codex CLI and records raw JSONL events, final reports, elapsed wall time, token/cache usage if exposed, requested model, package hash and actual native events. The isolated Triage study sends complete, losslessly decoded files and the compact 74-SEC map in fresh Luna requests. No classification history or ground-truth labels are included in those prompts. The standard full-audit package gives each fresh Triage child only its assigned IDs, paths and measured bytes; the child reads the complete assigned files into its own context before classifying. This avoids copying large source payloads through the Root-to-child tool message while preserving full-text Triage. The A study measures the classifier with directly attached complete text; its fixed system prompt hash records that prompt revision, and does not measure native path-read transport. Classification rules were unchanged by the later transport note. The full audit experiments read the exact role Skills from the corresponding declarative package and require actual native role results; the harness does not implement stage orchestration or supply synthetic stage responses. `tests/benchmark/evaluate_results.py` scores persisted outputs post-hoc; only complete-coverage audits receive Recall, Precision or pairwise speedup values. It reports candidate-detection recall separately from confirmed-issue recall, and Precision stays null when a run has no confirmed candidates.

The three generated corpora contain exactly 30, 250 and 1,200 files. Each combines the 25-file controlled seed, two real repository source files and three generated exact-size boundary files; the remaining entries are unique value-only DTOs. Corpus paths and every file's byte count/SHA-256 are in the external `corpus-manifest.json`. The evaluator key is stored separately at `tests/benchmark/ground-truth.json` and is never copied into a target or agent prompt.

The Triage variants are A1 `1 file/16 KiB`, A2 `4/8 KiB`, A3 `4/16 KiB`, A4 `4/32 KiB`, A5 `4/64 KiB`, A6 `8/16 KiB`, and A7 `16/16 KiB`. The 16 KiB per-file limit stays fixed. Count and aggregate-byte limits are enforced together; files unable to fit a smaller experimental batch bypass Triage for that variant. Each configuration uses a reproducible fixed shuffle and at least three identical-prompt repetitions. Cache effectiveness is reported only from host cached-input-token telemetry. The Codex CLI exposes no cache-reset control, so no genuinely cold-cache run can be guaranteed; the harness records first-request position and measured cache use separately.

Experiment B compares V1, a temporary V2-without-Triage package and standard V2 with mandatory Triage under the same corpus, model, scope, read-only permissions and finite execution settings. For V1 only, the native thread limit reserves one extra slot for its nested Scanner-to-Finder call; the active worker cap remains the requested level. Experiment C sets the V2 native thread limit and worker cap to 1, 2, 4 and 8. Codex defines this setting as the maximum number of concurrently open spawned-agent threads per session ([configuration schema](https://github.com/openai/codex/blob/main/codex-rs/core/config.schema.json)). The no-Triage control exists only in an isolated external generated package; no product option is added.

## Corpus snapshot

| Corpus | Files | Total source bytes | Boundary files |
| --- | ---: | ---: | --- |
| Small | 30 | 68,108 | 16,383 / 16,384 / 16,385 |
| Medium | 250 | 80,208 | 16,383 / 16,384 / 16,385 |
| Large | 1,200 | 132,458 | 16,383 / 16,384 / 16,385 |

These totals are from the prepared snapshot at `/private/tmp/SecurityAuditorV2CorpusFinal`; `tests/benchmark/prepare_corpus.py` recreates the files and manifest. The exact byte sizes were checked from raw UTF-8 bytes. The corpus contains planted SQL injection, object authorization, path traversal, anonymous administrative action, SSRF, unsafe deserialization configuration and workflow state hypotheses, plus defensive and negative-control flows. The evaluator key contains full labels and is excluded from agent access.

## Experiment status and results

Full-audit measurements are entered only after each native Luna run completes and its raw records are saved. Static builds and compatibility checks are not audit measurements.

| Experiment | Status | Runs | Time, calls, tokens/cache | Quality/coverage |
| --- | --- | ---: | --- | --- |
| A1–A7 isolated Triage, final prompt v2 | Complete | 21 | see per-run table below | 100% suspicious-file routing recall; 0 malformed |
| B V1 on Medium | Timed out, incomplete | 1 full attempt; 3 earlier attempts excluded | 7,200 s wall time; usage unavailable | 199 CLI events, partial V1 workflow, coverage incomplete; no score |
| B V2 without Triage on Medium | Complete with unresolved candidates | 1 | 1,673.9 s; 47 agent launches; 7,719,100 input / 7,630,609 cached / 32,920 output tokens | 250/250 Discovery files full; 7/7 planted issue hypotheses detected; 0 confirmed, 8 unresolved; full security confirmation coverage not established |
| B V2 with mandatory Triage on Medium | Complete with unresolved candidates | 1 eligible; 7 incomplete attempts excluded | 3,723.4 s; 83 launches; 17,964,941 input / 17,855,158 cached / 46,128 output tokens | 42/42 routed or bypassed files fully discovered; 7/7 planted issue hypotheses detected; 0 confirmed, 1 false-positive classification, 7 unresolved |
| C V2 concurrency 1/2/4/8 | Complete; C1 reuses B V2-Triage p1; C2 ineligible | 4/4 | p1: 3,723.4 s; p2: 1,856.3 s (incomplete); p4: 1,421.8 s; p8: 1,105.7 s | p4: 2.62×, p8: 3.37× faster than p1; p8 is 1.29× faster than p4 |

#### V1 timeout evidence (excluded from pairwise scoring)

The V1 full workflow ran for the harness limit of 7,200 seconds and returned no final answer or final metrics block. Its captured partial stream contains 199 CLI events and shows real Inventory, Scheduler and File Scanner activity. The coordinator reported two accepted routes before its inventory continuation hit the native thread limit; later it rejected an invalid AdminService assignment, and the 16,383-byte boundary specimen exceeded V1's per-response source-read limit because it is one 16,337-byte physical line. A Scanner also attempted two Finders while the configured worker cap was one, so that result was rejected. V1 continued other work but did not complete the target before timeout. The CLI did not expose a completed turn-usage object; token counts, candidates and agent totals remain unavailable rather than zero. This is a genuine partial run, not a completed V1 audit, and is excluded from Recall, Precision, coverage comparison and speedup.

#### V2 without Triage on Medium

The native V2 control completed in 1,673.9 seconds. Discovery read all 250 selected files fully, with no partial or unreviewed files. The audit returned eight candidates, including every one of the seven planted issue hypotheses (candidate-detection recall 7/7); it confirmed none and left all eight unresolved. The source-only corpus does not establish a deployed, externally reachable service, which the package's proof gate requires before confirmation. Confirmed-issue recall is therefore 0/7 for this run and Precision is undefined because no candidates were confirmed. This is not a full-security-coverage pass: the mechanically derived Discovery scope coverage is complete while the root's `coverage_complete` metric is false. The host exposed 7,719,100 input tokens (7,630,609 cached), 32,920 output tokens (14,553 reasoning), and 47 native launches: 28 Discovery, 10 Investigator, 8 Verifier and 1 Inspector. Per-file read operation and byte counters were not exposed.

#### V2 with mandatory Triage on Medium

The completed Luna run took 3,723.4 seconds (62.1 minutes) at concurrency 1. Triage accounted for 249 files: 41 Y, 208 N and one 16,385-byte direct bypass. Discovery fully reviewed all 42 Y/bypassed primary files; the 208 N files remain context-only and do not count as Discovery review or as a security review. Candidate detection matched all seven planted issue hypotheses (7/7), as it did without Triage. The eight hypotheses comprise seven unresolved vulnerabilities and one correctly rejected synthetic-credential claim. No candidate was confirmed: confirmed-issue recall is 0/7 and Precision is undefined; there were no false confirmed vulnerabilities.

Against the same-medium V2 control, mandatory Triage took 2.22× as long (3,723.4 s vs. 1,673.9 s, a 122.4% increase) and increased native agent launches from 47 to 83 (+76.6%). It reduced Discovery primary files from 250 to 42 (83.2%) and Discovery launches from 28 to 5, while adding 65 Triage launches. Total input tokens rose from 7,719,100 to 17,964,941 (2.33×); output rose from 32,920 to 46,128. Luna reported 17,855,158 cached input tokens for the Triage run (99.39%); the control reported 7,630,609 (98.85%). The host has no cache reset, so these are observed warm-cache ratios, not controlled cold-cache comparisons. Source-read operation/byte counts and repeated-read counts were not exposed.

This is a clear negative end-to-end speed result for Triage at serial concurrency. It removes 83.2% of primary Discovery work but does not reduce total launches or tokens, and it more than doubles wall time. The measured cause is the required fresh Triage assignment per small batch: the 249 eligible files imply at least 63 four-file batches, while the run made 65 Triage launches because one out-of-order `DateFormatting.cs` result was discarded and classified later and one wrong-role Skill launch required a retry. The run log also records one rejected native `wait` argument and a 60-minute Luna WebSocket limit; the CLI reconnected automatically and completed with exit code 0. These did not invalidate the final file accounting. The bounded 4-file/16 KiB policy and independent fresh contexts constrain serial throughput; the concrete mitigation within the owner's limits is to keep Triage dispatch saturated up to the configured native concurrency and preserve one checked deterministic cursor. Experiment C measures that mitigation at 2/4/8. If parallel dispatch still misses the required speed, the 4-file cap and fresh-context rule must be revisited by the owner; widening the byte cap alone cannot combine more than four files.

The final report reports `coverage_complete: true` for complete Triage accounting plus full Discovery review of all Y/bypassed files. This is routing coverage under the V2 protocol, not a claim that the 208 N files received full security review. The separate Discovery-scope metric is 42/42; the V2-without-Triage control is 250/250.

#### Experiment C, concurrency 2 — incomplete selection accounting

The single C2 native Luna run completed in 1,856.3 seconds (30.9 minutes), using 14,092,670 input tokens (13,999,071 cached), 38,504 output tokens (12,678 reasoning), and 90 launches: 66 Triage, 4 Discovery, 8 Investigator, 12 Verifier, 0 Inspector. It reported 248 Triage decisions (26 Y, 222 N), one direct bypass, 27 full Discovery files, and eight candidates: one confirmed medium finding, none classified false positive, and seven unresolved.

This run is not comparison-eligible. The controlled Medium manifest contains 250 files, and every path matches the canonical eligibility policy. The report claimed 249 eligible files and the routing counts account for only 249 (248 Triage outcomes plus one bypass), leaving one manifest-eligible path unaccounted for. The auditor's `coverage_complete: true` line therefore conflicts with its own selection count and was rejected by the harness. Post-hoc matching maps all seven planted issue hypotheses to candidates, and the one confirmed candidate maps to a planted issue; the missing path still makes Recall/Precision unscored for the full audit. Do not use the reported 1/7 match as a complete-audit Recall score. The p2 result remains in raw JSONL as a useful negative coverage signal. This mismatch motivated an explicit unique-path ledger and count-reconciliation invariant in the root workflow and IDD.

#### Experiment C, concurrency 4

The C4 Luna audit completed in 1,421.8 seconds (23.7 minutes) with 99 launches: 67 Triage, 17 Discovery, 10 Investigator and 5 Verifier. It used 16,214,903 input tokens (16,064,352 cached; 99.1%) and 59,172 output tokens (31,860 reasoning). All 250 eligible files were accounted for: 249 Triage decisions (53 Y, 196 N) and one direct bypass. Discovery fully reviewed all 54 Y/bypassed files with no partial or unreviewed primary files.

Nine candidates were returned and none was confirmed; the candidate list contains eight unresolved rows and one row with a missing verifier status, which is treated as unresolved for post-hoc scoring. The aggregate telemetry line reported eight unresolved, so its finding counters do not sum to its nine candidates. The harness retains both the returned row and mechanically derived counts; quality analysis uses nine candidates, nine unresolved, zero confirmed and zero false-positive confirmations. Strict post-hoc matching detected six of seven planted issue hypotheses (85.7%). The workflow transition behavior was described in a candidate, but Luna labeled it SEC-005 instead of the expected SEC-010/SEC-006, so the evaluator records a taxonomy mismatch. Complete-audit confirmed-issue recall was 0/7 and Precision is undefined because no candidate was confirmed.

Root recovered a missing Y-routed `ProfileDto.cs` Discovery assignment before closure. It also read the 16,385-byte bypass file in two complete line ranges and rejected three Triage results produced under the wrong Skill entry point, rerunning those batches once under the internal Triage Skill. A SQL verifier's initial confirmation was sent to an independent re-verification because it did not resolve the inert-hosting proof gate. These retries are included in time, usage and 99 launches. C4 is eligible for comparison because the final path ledger and routed Discovery intervals reconciled.

#### Experiment C, concurrency 8

The C8 Luna audit completed in 1,105.7 seconds (18.4 minutes) with 85 launches: 65 Triage, 5 Discovery, 9 Investigator, 3 Verifier and 3 Inspector. It used 10,466,815 input tokens (10,357,127 cached; 99.0%) and 46,312 output tokens (19,013 reasoning). Triage accounted for 249 files (21 Y, 228 N) and one direct bypass; all 22 routed/bypassed files received full Discovery review, with none partial or unreviewed.

C8 returned eight candidates, all unresolved; it confirmed no vulnerabilities and produced no false confirmed findings. Post-hoc candidate detection matched all seven planted issue hypotheses (7/7), while confirmed-issue recall is 0/7 and Precision is undefined. Compared with p1, p8 was 3.37× faster. Compared with p4, p8 was 1.29× faster, with 14.3% more candidate-detection recall in this single run. Native launches were close to serial (85 vs. 83), so higher concurrency improved wall time without demonstrating a reduction in agent launches. Input tokens fell 41.7% vs. p1, but all cache ratios are uncontrolled and warm; the host has no cache reset. CPU/memory and measured simultaneous child counts were not exposed.

| V2 concurrency | Eligible? | Wall seconds | Speedup vs. p1 | Launches | Input tokens | Cached input | Candidate detection | Confirmed / false confirmed |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (B p1 reused as C1) | Yes | 3,723.4 | 1.00× | 83 | 17,964,941 | 99.39% | 7/7 | 0 / 0 |
| 2 (C2) | No: one eligible file unaccounted | 1,856.3 | Not scored | 90 | 14,092,670 | 99.34% | 7/7 matched post hoc, but no complete-audit score | 1 true / 0 |
| 4 (C4) | Yes | 1,421.8 | 2.62× | 99 | 16,214,903 | 99.07% | 6/7 | 0 / 0 |
| 8 (C8) | Yes | 1,105.7 | 3.37× | 85 | 10,466,815 | 98.95% | 7/7 | 0 / 0 |

#### Incomplete V2 Triage attempts, excluded

The first attempt was interrupted at startup after the enumerator used a source-code-only list and omitted the eligible `appsettings.json`; its stream and explicit aborted status are retained, but it has no benchmark metrics. A second attempt selected all 250 files, classified 3 as Y and sent the 16,385-byte boundary file to Discovery, then stopped with 247 files pending after one candidate completed terminal review. That partial run took 252.3 seconds and used 1,004,269 input tokens (951,121 cached), 7,995 output tokens (3,469 reasoning) and four native launches (one each for Triage, Discovery, Investigator and Verifier). Discovery covered only 3 files; no files were classified N; one candidate remained unresolved. The run did not hit a documented budget or tool barrier, so it exposed a queue-continuation defect in Root's instructions. A third attempt confirmed that the host returned the full 16,383-byte text, but Root planned to skip Triage based only on concern about forwarding a long task message; that run was stopped before scoring. A fourth attempt was stopped before Triage because one stale `source-reading.md` paragraph still prescribed parent-to-child source copying. A fifth attempt blocked during File Selection: Codex's read-only sandbox denied the here-document temporary file used by the inline script, so no agents launched. It took 60.6 seconds and reported 377,229 input tokens (341,518 cached), 2,662 output tokens (1,067 reasoning), zero source reads and zero agent launches. The selection recipe and packaging test were changed to use in-memory Python source and `awk | bash -s`; both Codex and Claude compatibility checks passed. A sixth attempt spent about 27 minutes in File Selection and was stopped after locating two remaining stale instructions in `root-guardrails.md` and `docs/architecture.md` that still required Root to pass whole source text. It produced no Triage result or audit report; elapsed time, token use, child launches and quality metrics were not captured by the harness. Its streaming event log, stderr and explicit status are retained. A seventh run on that corrected instruction package then stopped in File Selection because the selector's Bash here-string also requires a temporary file in this read-only sandbox. It took 41.9 seconds and used 208,404 input tokens (171,948 cached), 1,892 output tokens (888 reasoning); the selected queue and Triage count are unknown, while source reads and agent launches are zero in the returned metrics. The raw record and event stream preserve the blocker. The selector now contains no here-strings or here-documents, and the updated compatibility test exercises both selection and content-priority blocks. The corrected Skill, guardrails, architecture guide and manual delegation scenario agree that standard assignments contain paths and sizes and each Triage child reads complete files into its own context. All seven incomplete attempts are excluded from architecture comparisons.

### A7 pilot — initial prompt, excluded from final comparison

This earlier A7 diagnostic used the initial Triage prompt and is preserved for comparison only. The final A1–A7 series below uses the later fixed prompt v2. Each pilot run offered the same 29 Triage-eligible files; the 16,385-byte boundary file bypassed Triage. Each run made four successful Luna requests. All 18 suspicious files routed to Discovery.

| Repetition | Cache state | Total seconds | Avg seconds / file | P50 / P95 request seconds | Input tokens | Cached input tokens | Output tokens | Reasoning tokens | Correct neutral N | Neutral Y | Suspicious N | Invalid responses |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | First observed request; warm by telemetry | 65.461 | 2.257 | 13.106 / 20.517 | 263,111 | 206,410 | 1,657 | 763 | 7 | 4 | 0 | 0 |
| 2 | Repeat; warm by telemetry | 57.420 | 1.980 | 16.855 / 17.625 | 238,194 | 183,137 | 1,587 | 739 | 7 | 4 | 0 | 0 |
| 3 | Repeat; warm by telemetry | 62.558 | 2.157 | 14.999 / 17.990 | 284,158 | 237,992 | 1,714 | 786 | 8 | 3 | 0 | 0 |

Across those 12 requests, the host reported 785,463 input tokens, of which 627,539 (79.9%) were cached, 4,958 total output tokens and 2,288 reasoning tokens as a breakdown. Reasoning is included in output-token totals and is not added a second time, consistent with the [OpenAI token-counting guide](https://developers.openai.com/api/docs/guides/token-counting). Even the first request had 54,263 of 69,026 input tokens cached. The host provides no cache-reset option, so a cold-cache condition was not available; all observed A7 requests were warm by the reported metric. Mean run time was 61.813 seconds. This is only the A7 Small result; it does not establish a package-size optimum or full-audit acceleration.

### A1–A7 final — Small corpus, prompt v2

All 21 runs used seed `20261214`, the same 30-file Small corpus, Luna, and the same fixed Triage prefix hash `4d1b907dfcbdc1ff8fb5205756852694cf0dc1559617c8c14ff765c96f39581a`. `Cold/warm` below counts requests with zero/positive cached input tokens; the host has no cache reset option, so these labels report measured usage rather than controlled cache sessions. Output includes reasoning; the separate reasoning column is a breakdown, not an additive amount.

| Run | Total s | Calls | Mean s / selected file | P50/P95 request s | Input/cached tokens | Output/reasoning tokens | Cold/warm requests | Suspicious N | Neutral N/Y | Invalid | Bypass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1/1 | 392.54 | 29 | 13.085 | 13.70/23.19 | 1,858,440/1,634,268 | 9,071/2,969 | 0/29 | 0 | 11/0 | 0 | 1 |
| A1/2 | 332.14 | 29 | 11.071 | 7.04/30.84 | 1,258,726/1,143,455 | 5,124/1,872 | 0/29 | 0 | 9/2 | 0 | 1 |
| A1/3 | 342.12 | 29 | 11.404 | 12.60/22.92 | 1,492,629/1,350,289 | 6,506/1,915 | 0/29 | 0 | 10/1 | 0 | 1 |
| A2/1 | 70.78 | 7 | 2.359 | 6.97/20.61 | 290,481/271,941 | 1,580/624 | 0/7 | 0 | 8/1 | 0 | 4 |
| A2/2 | 61.51 | 7 | 2.050 | 6.32/14.73 | 316,339/281,870 | 1,040/195 | 0/7 | 0 | 8/1 | 0 | 4 |
| A2/3 | 85.12 | 7 | 2.837 | 11.73/20.43 | 362,744/331,855 | 1,974/751 | 0/7 | 0 | 8/1 | 0 | 4 |
| A3/1 | 102.56 | 10 | 3.419 | 6.59/18.38 | 453,218/400,168 | 1,900/584 | 0/10 | 0 | 10/1 | 0 | 1 |
| A3/2 | 83.68 | 10 | 2.789 | 6.06/17.67 | 356,641/330,743 | 1,656/841 | 0/10 | 0 | 11/0 | 0 | 1 |
| A3/3 | 126.34 | 10 | 4.211 | 11.02/22.08 | 502,007/446,770 | 2,748/1,146 | 0/10 | 0 | 8/3 | 0 | 1 |
| A4/1 | 95.31 | 8 | 3.177 | 12.17/24.42 | 413,176/381,850 | 2,016/846 | 0/8 | 0 | 10/1 | 0 | 1 |
| A4/2 | 90.84 | 8 | 3.028 | 8.44/21.77 | 365,187/316,290 | 1,798/543 | 1/7 | 0 | 10/1 | 0 | 1 |
| A4/3 | 77.14 | 8 | 2.571 | 6.26/18.21 | 323,462/287,385 | 1,485/452 | 0/8 | 0 | 10/1 | 0 | 1 |
| A5/1 | 83.70 | 8 | 2.790 | 7.50/15.88 | 366,644/333,966 | 1,780/719 | 0/8 | 0 | 8/3 | 0 | 1 |
| A5/2 | 101.53 | 8 | 3.384 | 7.61/36.54 | 365,572/328,986 | 1,789/710 | 0/8 | 0 | 10/1 | 0 | 1 |
| A5/3 | 103.55 | 8 | 3.452 | 8.85/23.71 | 283,692/247,797 | 1,646/679 | 0/8 | 0 | 9/2 | 0 | 1 |
| A6/1 | 111.60 | 6 | 3.720 | 21.64/25.12 | 336,416/306,795 | 2,061/800 | 0/6 | 0 | 9/2 | 0 | 1 |
| A6/2 | 96.71 | 6 | 3.224 | 11.80/26.73 | 275,672/245,983 | 1,480/602 | 0/6 | 0 | 9/2 | 0 | 1 |
| A6/3 | 129.79 | 6 | 4.326 | 15.81/41.59 | 310,947/271,464 | 1,759/757 | 0/6 | 0 | 11/0 | 0 | 1 |
| A7/1 | 75.36 | 4 | 2.512 | 16.81/24.07 | 235,114/180,490 | 2,041/1,059 | 0/4 | 0 | 6/5 | 0 | 1 |
| A7/2 | 68.35 | 4 | 2.278 | 14.78/23.86 | 202,455/175,254 | 1,538/797 | 0/4 | 0 | 8/3 | 0 | 1 |
| A7/3 | 116.21 | 4 | 3.874 | 20.90/46.49 | 237,178/213,655 | 1,138/326 | 0/4 | 0 | 11/0 | 0 | 1 |

| Variant | Files / batch bytes | Mean total s | Calls/run | Mean s / selected file | Mean request P50/P95 s | Cached input % | Neutral N/Y total | Neutral bypass direct | Suspicious recall | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 1 / 16,384 | 355.60 | 29 | 11.853 | 11.11/25.65 | 89.5% | 30/3 | 3 | 54/54 | 0 |
| A2 | 4 / 8,192 | 72.47 | 7 | 2.416 | 8.34/18.59 | 91.3% | 24/3 | 9 | 54/54 | 0 |
| A3 | 4 / 16,384 | 104.19 | 10 | 3.473 | 7.89/19.38 | 89.8% | 29/4 | 3 | 54/54 | 0 |
| A4 | 4 / 32,768 | 87.76 | 8 | 2.925 | 8.95/21.47 | 89.4% | 30/3 | 3 | 54/54 | 0 |
| A5 | 4 / 65,536 | 96.26 | 8 | 3.209 | 7.99/25.38 | 89.6% | 27/6 | 3 | 54/54 | 0 |
| A6 | 8 / 16,384 | 112.70 | 6 | 3.757 | 16.42/31.15 | 89.3% | 29/4 | 3 | 54/54 | 0 |
| A7 | 16 / 16,384 | 86.64 | 4 | 2.888 | 17.50/31.47 | 84.4% | 25/8 | 3 | 54/54 | 0 |

![Mean Triage wall time by batch variant](images/declarative-v2-triage-time.svg)

![Mean Luna request count by batch variant](images/declarative-v2-triage-calls.svg)

Final v2 processed 600 Triage-eligible file instances across the 21 runs; 30 additional entries bypassed Triage due to the per-file or experimental batch-byte limit. All 378/378 suspicious instances reached Discovery (375 classified Y and 3 bypassed by A2's 8 KiB batch cap). Among neutral files, 194 were correctly classified N, 31 were classified Y and 27 bypassed directly to Discovery. Across 216 calls, Luna reported 10,606,740 input tokens (9,481,274 cached; 89.4%), 52,130 output tokens including 19,187 reasoning tokens. Earlier diagnostic runs exposed the two false-negative causes that prompted these final instructions: safe-looking `JsonPolicy.cs` and a build script launching an external process. A prior 8-file request also returned only 4 of 8 rows; fail-open sent the entire batch to Discovery. The final v2 matrix had no suspicious N labels and no malformed responses. Those diagnostic records remain in their separate JSONL files and are excluded from final v2 comparisons.

The host provides no cache-reset option. All requests in the final v2 set reported some cached input; the diagnostic sets included a few requests with zero cached tokens. This separates observed cache use without claiming the run began with a fully cold cache. Total output token usage includes reasoning, as described in the [OpenAI token-counting guide](https://developers.openai.com/api/docs/guides/token-counting).

Full runs are recorded as JSONL under `tests/benchmark/results/`. Missing child traces, per-agent model IDs, source-operation counters or cache counters remain null and are described as host telemetry limits. The Triage-only quality and timing above do not establish full-audit recall or speedup.

## Analysis, charts and recommendation

Charts are generated by `tests/benchmark/render_charts.py` only from saved completed runs. A charts show final prompt-v2 Small measurements; B and C charts include only complete, coverage-reconciled native runs. A2 had the lowest mean Triage time on Small, but its 8 KiB batch limit bypassed a 9,871-byte suspicious build script directly to Discovery; the required production setting remains A3 at four files and 16 KiB per batch.

On Medium, V2 with Triage at serial concurrency was 2.22× slower than V2 without Triage, despite routing 208 files away from Discovery. This is a negative isolated Triage result. Increasing concurrency on the Triage architecture produced real wall-time gains in the eligible runs: p4 was 2.62× faster than p1 and p8 was 3.37× faster; p8 was 1.29× faster than p4. The complete p8 run received strict 7/7 candidate matches; p4's workflow candidate captured the transition behavior but had the wrong SEC identifier and scored 6/7. These quality results and timings are single observations per level, with uncontrolled warm cache. P8 had 85 launches versus 83 at p1 and therefore did not reduce launches. The missing V1 completion means the ≥10× V2-over-V1 speed and ≤5 percentage-point Recall-loss targets cannot be scored; sequential ≥5× speed and ≥90% fewer launches are not demonstrated. V1 timed out at two hours, and full-audit confirmed-issue Recall on eligible V2 runs was 0/7 because the proof gate left candidates unresolved.

The observed p8 timing is the best of these one-run measurements, but it does not establish a stable production optimum: the p2 run is incomplete, p4's workflow candidate had a SEC-label mismatch, cache state was not controlled, and host CPU/memory/overlap counters were unavailable. Keep the product’s fixed four-file/16 KiB Triage limits. For a future deployment setting, p8 is the fastest tested setting with 7/7 candidate detection, while the independent-Triage speed result remains negative and V1 comparison remains unavailable. Do not claim cold-cache gains, confirmed Recall, a 10× V1 speedup, or a 90% launch reduction.

![Eligible full-audit wall time on Medium](images/declarative-v2-medium-audit-time.svg)

![Eligible V2 wall time by concurrency on Medium](images/declarative-v2-concurrency-time.svg)

For the run matrix and reproduction commands, see [the experiment protocol](../tests/manual/declarative-v2.md). Machine-readable raw records are the source of truth for this report.
