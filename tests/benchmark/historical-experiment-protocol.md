# Declarative V2 benchmark and native acceptance protocol

> Historical protocol for experiments completed before the approved V2 architecture. It includes superseded architecture variants and is retained only as context for the preserved results. Current product acceptance is in `tests/manual/declarative-v2.md`.

Run only against the inert generated corpora. The harness launches Codex CLI with the host-confirmed `gpt-6-luna` identifier, read-only sandbox, no approvals, isolated ephemeral sessions, and native agent tools. It stops if Luna is absent from the local model catalog or Codex is not authenticated. It never substitutes another model.

## Prepare inputs and variants

```sh
python3 tests/benchmark/prepare_corpus.py --out /tmp/SecurityAuditorV2Corpus
python3 scripts/build_plugins.py --platform codex
python3 tests/benchmark/harness.py prepare-variants --output /tmp/SecurityAuditorV2Variants
```

The target folders contain exactly 30, 250 and 1,200 files and no README, labels, harness or answer key. `tests/benchmark/ground-truth.json` is evaluator-only. Do not copy it into a target or include it in any root/agent prompt. The source targets are immutable during each run.

## Experiment A — isolated Triage

```sh
python3 tests/benchmark/harness.py triage \
  --manifest /tmp/SecurityAuditorV2Corpus/corpus-manifest.json \
  --corpus small \
  --repetitions 3 \
  --seed 20261214 \
  --output tests/benchmark/results/experiment-a-small.jsonl
```

This compares A1 `1/16 KiB`, A2 `4/8 KiB`, A3 `4/16 KiB`, A4 `4/32 KiB`, A5 `4/64 KiB`, A6 `8/16 KiB`, and A7 `16/16 KiB`. File limit remains 16 KiB; a file that cannot fit a smaller byte budget bypasses that experiment's Triage batch. Batches use deterministic shuffled order, complete UTF-8 file contents, stable IDs local to the batch, and joint count/byte enforcement. The same compact 74-SEC classifier prefix is used for every request. Three exact-prompt repetitions are recorded; the first request is the cold-order reference and later requests are warm-order repetitions. Treat cache as measured only when the host returns cached-input-token counts.

Raw per-request JSONL is written next to the summary. It records full assigned file hashes/sizes, batch membership, exact model output, latency, exposed usage/events and malformed-output fallback. Required metrics that the host does not expose remain null. File-level quality is scored only after model output is stored, using the separate evaluator key.

## Experiment B — complete audit architectures

Use the prepared variants and the same corpus, target, `SCOPE=.`, model, stage budgets, permissions and worker-task concurrency for each run. V1 reserves one extra native thread slot for its nested Scanner-to-Finder call; the V1 worker-task cap remains the requested `--parallelism`. V2 uses the requested parallelism as its native thread cap. Each command executes the full declared workflow in a fresh Codex session and waits for its actual native agents; no stage response is mocked.

```sh
python3 tests/benchmark/harness.py audit --experiment B \
  --manifest /tmp/SecurityAuditorV2Corpus/corpus-manifest.json \
  --variants-manifest /tmp/SecurityAuditorV2Variants/variants.json \
  --corpus medium --architecture v1 --parallelism 1 \
  --output tests/benchmark/results/experiment-b-medium.jsonl
python3 tests/benchmark/harness.py audit --experiment B \
  --manifest /tmp/SecurityAuditorV2Corpus/corpus-manifest.json \
  --variants-manifest /tmp/SecurityAuditorV2Variants/variants.json \
  --corpus medium --architecture v2-no-triage --parallelism 1 \
  --output tests/benchmark/results/experiment-b-medium.jsonl
python3 tests/benchmark/harness.py audit --experiment B \
  --manifest /tmp/SecurityAuditorV2Corpus/corpus-manifest.json \
  --variants-manifest /tmp/SecurityAuditorV2Variants/variants.json \
  --corpus medium --architecture v2-triage --parallelism 1 \
  --output tests/benchmark/results/experiment-b-medium.jsonl
```

V1 is built from historical baseline commit `c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4`. V2 without Triage is a temporary generated declarative package; it does not add a product switch and must not be installed or shipped. V2 with Triage uses the canonical current package. The harness records package hashes and architecture diffs.

## Experiment C — native parallelism

Run the mandatory-Triage V2 architecture on one identical Medium corpus at actual Codex native thread caps 1, 2, 4 and 8. `agents.max_concurrent_threads_per_session` is set in the test CLI invocation, and the same worker cap is given to Root. Record observed overlap from native events when exposed; a requested cap alone is not evidence that the host achieved it.

```sh
for n in 1 2 4 8; do
  python3 tests/benchmark/harness.py audit --experiment C \
    --manifest /tmp/SecurityAuditorV2Corpus/corpus-manifest.json \
    --variants-manifest /tmp/SecurityAuditorV2Variants/variants.json \
    --corpus medium --architecture v2-triage --parallelism "$n" \
    --output tests/benchmark/results/experiment-c-medium.jsonl
done
```

## Evidence and completion

Keep raw records unchanged. Summaries distinguish measured values, host-reported values, unavailable metrics and evaluator-derived quality. Inspect the event stream for actual agent starts/results and source tool operations. If tool traces or cached token usage are hidden, record them as unavailable. Triage N is routing, never review coverage. Use the independent Verifier outcome for confirmed-finding recall/precision; do not score an unverified candidate as confirmed. Report scope, partial coverage and unresolved hypotheses. No pass or performance claim follows from package validation alone.

Render the deterministic charts from saved eligible records with `python3 tests/benchmark/render_charts.py`.

Run `python3 tests/benchmark/evaluate_results.py` after completing the audit runs. It reads the evaluator key only post-hoc and emits `tests/benchmark/results/evaluation.json`; Recall, Precision and pairwise speedups remain null unless the corresponding audit reports complete coverage.
