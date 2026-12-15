#!/usr/bin/env python3
"""Archived post-hoc scoring for prior runs; the evaluator key never reaches agents."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "tests/benchmark/results"
KEY = ROOT / "tests/benchmark/ground-truth.json"


def load_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sec_set(value) -> set[str]:
    if isinstance(value, str):
        values = [value]
    elif isinstance(value, list):
        values = [item for item in value if isinstance(item, str)]
    else:
        values = []
    return {match.upper() for item in values for match in re.findall(r"SEC-\d{3}", item, re.IGNORECASE)}


def candidate_files(value) -> set[str]:
    if isinstance(value, str):
        values = [value]
    elif isinstance(value, list):
        values = [item for item in value if isinstance(item, str)]
    else:
        values = []
    return {Path(item).name.casefold() for item in values}


def issue_match(candidate: dict, issue: dict, issues: list[dict]) -> bool:
    files = candidate_files(candidate.get("files"))
    expected_files = {Path(item).name.casefold() for item in issue.get("files", [])}
    if not files.intersection(expected_files):
        return False
    other_files = {Path(item).name.casefold() for other in issues if other["id"] != issue["id"]
                   for item in other.get("files", [])}
    unique_anchors = expected_files - other_files
    if unique_anchors and not files.intersection(unique_anchors):
        return False
    expected_secs = sec_set(issue.get("candidate_sec", []))
    if expected_secs:
        return bool(sec_set(candidate.get("sec")).intersection(expected_secs))
    # Some seeded issues intentionally have no direct canonical SEC mapping.
    # In that case the file anchors and narrow semantic claim check below are
    # authoritative; an agent's nearest SEC label must not hide a detected issue.
    claim = str(candidate.get("claim", "")).casefold()
    return any(term in claim for term in ("deserialize", "deserializ", "typenamehandling", "type name handling"))


def score_audit(record: dict, key: dict) -> dict:
    findings = record.get("benchmark_findings")
    if not isinstance(findings, list):
        return {"comparison_eligible": False, "score_status": "unscorable_missing_findings"}
    issues = {issue["id"]: issue for issue in key["issues"]}
    expected = set(key["adjudication"]["expected_confirmed_issue_ids"])
    found, detected = set(), set()
    matched_candidates: dict[int, str] = {}
    for index, candidate in enumerate(findings):
        if not isinstance(candidate, dict):
            continue
        for issue_id, issue in issues.items():
            if issue_match(candidate, issue, list(issues.values())):
                matched_candidates[index] = issue_id
                if issue_id in expected:
                    detected.add(issue_id)
                if candidate.get("verifier_status") == "confirmed" and issue_id in expected:
                    found.add(issue_id)
                break
    confirmed_indices = [i for i, item in enumerate(findings)
                         if isinstance(item, dict) and item.get("verifier_status") == "confirmed"]
    true_confirmed = sum(i in matched_candidates and matched_candidates[i] in expected for i in confirmed_indices)
    false_confirmed = len(confirmed_indices) - true_confirmed
    metrics = record.get("benchmark_metrics") or {}
    discovery_complete, coverage_reason = harness_coverage(record)
    full_files = metrics.get("discovery_full_files")
    partial_files = metrics.get("discovery_partial_files")
    unreviewed_files = metrics.get("discovery_unreviewed_files")
    expected_files = record.get("corpus_file_count")
    coverage_complete = (isinstance(expected_files, int) and full_files == expected_files
                         and partial_files == 0 and unreviewed_files == 0)
    routing_complete = record.get("routing_complete", True)
    discovery_analysis_complete = record.get("discovery_analysis_complete", discovery_complete)
    pipeline_complete = record.get("pipeline_completed")
    if pipeline_complete is None:
        pipeline_complete = (record.get("llm_process_exit_code") == 0
                             and "Status: BLOCKED" not in str(record.get("final_report", ""))
                             and bool(metrics.get("agent_launches_total")))
    complete = bool(pipeline_complete and discovery_complete and routing_complete and discovery_analysis_complete)
    return {
        "comparison_eligible": complete,
        "score_status": ("scored" if complete else record.get("audit_status", "incomplete")),
        "architecture": record.get("architecture"),
        "parallelism": record.get("parallelism"),
        "elapsed_seconds": record.get("elapsed_seconds"),
        "candidate_count": len(findings),
        "confirmed_candidate_count": len(confirmed_indices),
        "true_confirmed_issue_count": true_confirmed,
        "false_positive_count": false_confirmed,
        "detected_issue_ids": sorted(detected),
        "recall_issue_count": f"{len(found)}/{len(expected)}",
        "recall": len(found) / len(expected) if complete and expected else None,
        "candidate_detection_recall": len(detected) / len(expected) if complete and expected else None,
        "precision": true_confirmed / len(confirmed_indices) if complete and confirmed_indices else None,
        "missed_confirmed_issue_ids": sorted(expected - found),
        "unresolved_candidate_count": sum(isinstance(item, dict) and item.get("verifier_status") in (None, "unresolved", "needs_verification") for item in findings),
        "agent_launches_total": metrics.get("agent_launches_total"),
        "effective_concurrency": metrics.get("effective_concurrency"),
        "coverage_complete": coverage_complete,
        "whole_scope_discovery_complete": coverage_complete,
        "reported_coverage_complete": metrics.get("coverage_complete"),
        "discovery_scope_coverage_complete": discovery_complete,
        "discovery_scope_coverage_reason": coverage_reason,
        "routing_complete": routing_complete,
        "discovery_analysis_complete": discovery_analysis_complete,
        "source_read_operations": metrics.get("source_read_operations"),
        "source_read_bytes": metrics.get("source_read_bytes"),
        "repeated_source_reads": metrics.get("repeated_source_reads"),
    }


def harness_coverage(record: dict) -> tuple[bool, str]:
    stored = record.get("discovery_scope_coverage_complete")
    reason = record.get("discovery_scope_coverage_reason")
    if isinstance(stored, bool):
        return stored, str(reason or "saved harness derivation")
    from harness import derive_discovery_scope_coverage
    return derive_discovery_scope_coverage(record.get("benchmark_metrics"),
                                           record.get("architecture", ""),
                                           int(record.get("expected_eligible_file_count",
                                                          record.get("corpus_file_count", 0))))


def pairwise_speedups(eligible: dict[str, dict]) -> dict[str, float | None]:
    """Keep the direct Triage ablation measurable even when V1 is incomplete."""
    paired: dict[str, float | None] = {}
    no_triage = eligible.get("v2-no-triage", {}).get("elapsed_seconds")
    with_triage = eligible.get("v2-triage", {}).get("elapsed_seconds")
    if no_triage and with_triage:
        paired["no_triage_over_triage_speedup"] = no_triage / with_triage
    integrated = eligible.get("v2-integrated-triage", {}).get("elapsed_seconds")
    if no_triage and integrated:
        paired["integrated_over_no_triage_speedup"] = no_triage / integrated
    if with_triage and integrated:
        paired["integrated_over_separate_triage_speedup"] = with_triage / integrated
    v1 = eligible.get("v1", {}).get("elapsed_seconds")
    if v1:
        for name, value in (("v2-no-triage", no_triage), ("v2-triage", with_triage)):
            paired[f"v1_over_{name}_speedup"] = v1 / value if value else None
    return paired


def concurrency_summary(audits: list[dict], scores: list[dict]) -> dict:
    """Score C levels only when selection and Discovery coverage reconcile."""
    rows = []
    for record, score in zip(audits, scores):
        is_c = record.get("experiment") == "C" and record.get("architecture") == "v2-triage"
        is_reused_c1 = (record.get("experiment") == "B" and record.get("architecture") == "v2-triage"
                        and record.get("parallelism") == 1)
        if is_reused_c1 and score.get("comparison_eligible") is not True:
            continue
        if not (is_c or is_reused_c1):
            continue
        metrics = record.get("benchmark_metrics") or {}
        rows.append({
            "parallelism": record.get("parallelism"),
            "source_experiment": record.get("experiment"),
            "comparison_eligible": score.get("comparison_eligible") is True,
            "elapsed_seconds": record.get("elapsed_seconds"),
            "speedup_vs_p1": None,
            "candidate_detection_recall": score.get("candidate_detection_recall"),
            "confirmed_issue_recall": score.get("recall"),
            "candidate_count": score.get("candidate_count"),
            "confirmed_candidate_count": score.get("confirmed_candidate_count"),
            "false_positive_count": score.get("false_positive_count"),
            "agent_launches_total": metrics.get("agent_launches_total"),
            "input_tokens": (record.get("usage") or {}).get("input_tokens"),
            "cached_input_tokens": (record.get("usage") or {}).get("cached_input_tokens"),
        })
    baseline = next((row["elapsed_seconds"] for row in rows
                     if row["parallelism"] == 1 and row["comparison_eligible"]
                     and row["elapsed_seconds"]), None)
    if baseline:
        for row in rows:
            if row["comparison_eligible"] and row["elapsed_seconds"]:
                row["speedup_vs_p1"] = baseline / row["elapsed_seconds"]
    p4 = next((r for r in rows if r["parallelism"] == 4 and r["comparison_eligible"]), None)
    p8 = next((r for r in rows if r["parallelism"] == 8 and r["comparison_eligible"]), None)
    return {
        "baseline_parallelism_1_seconds": baseline,
        "p8_over_p4_speedup": (p4["elapsed_seconds"] / p8["elapsed_seconds"]
                               if p4 and p8 and p4["elapsed_seconds"] and p8["elapsed_seconds"] else None),
        "runs": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=RESULTS / "evaluation.json")
    args = parser.parse_args()
    key_data = KEY.read_bytes()
    key = json.loads(key_data)
    audits = load_jsonl(RESULTS / "experiment-b-medium.jsonl")
    audits += load_jsonl(RESULTS / "experiment-c-medium.jsonl")
    architecture_audits = load_jsonl(RESULTS / "experiment-v2-integrated-triage-abc-p8.jsonl")
    audits += architecture_audits
    scores = [score_audit(row, key) for row in audits]
    repeat_audits = load_jsonl(RESULTS / "experiment-v2-integrated-triage-abc-p8-repeats.jsonl")
    repeat_scores = [score_audit(row, key) for row in repeat_audits]
    eligible = {row.get("architecture"): score_audit(row, key)
                for row in audits if row.get("experiment") == "B"
                and score_audit(row, key).get("comparison_eligible") is True}

    triage = load_jsonl(RESULTS / "experiment-a-small-final-v2-A1-A7.jsonl")
    per_variant = {}
    for row in triage:
        item = per_variant.setdefault(row["variant"], {"runs": 0, "seconds": [], "calls": 0,
                                                        "suspicious_routed": 0, "suspicious_total": 0,
                                                        "invalid_responses": 0, "neutral_n": 0,
                                                        "neutral_y": 0, "neutral_bypassed": 0})
        item["runs"] += 1
        item["seconds"].append(row.get("total_seconds"))
        item["calls"] += row.get("llm_requests", 0)
        item["suspicious_routed"] += row.get("suspicious_files_routed_to_discovery", 0)
        item["suspicious_total"] += row.get("suspicious_files_seen", 0)
        item["invalid_responses"] += row.get("invalid_model_responses", 0)
        item["neutral_n"] += row.get("correctly_filtered_neutral_files", 0)
        item["neutral_y"] += row.get("neutral_files_wrongly_routed_to_discovery", 0)
        bypass = row.get("bypass", [])
        neutral_patterns = set(key.get("neutral_file_families", []))
        import fnmatch
        item["neutral_bypassed"] += sum(any(fnmatch.fnmatchcase(Path(x["path"]).name, pat) for pat in neutral_patterns) for x in bypass)
    for item in per_variant.values():
        item["mean_seconds"] = sum(item.pop("seconds")) / item["runs"]
        item["suspicious_recall"] = item["suspicious_routed"] / item["suspicious_total"] if item["suspicious_total"] else None
        item["mean_calls_per_run"] = item["calls"] / item["runs"]

    paired = pairwise_speedups(eligible)
    output = {
        "schema_version": 1,
        "evaluator_key_sha256": hashlib.sha256(key_data).hexdigest(),
        "truth_key_path": str(KEY.relative_to(ROOT)),
        "triage_a_small_final_v2": per_variant,
        "full_audits": scores,
        "paired_experiment_b_speedups": paired,
        "v2_three_architecture_comparison": {
            "scope": "Only the new A/B/C Medium p8 runs are compared here.",
            "runs": [
                {**score_audit(row, key), "experiment": row.get("experiment"),
                 "baseline_commit": row.get("baseline_commit"),
                 "manifest_content_validation": row.get("manifest_content_validation"),
                 "filesystem_inventory_validation": row.get("filesystem_inventory_validation"),
                 "path_ledger_validation": row.get("path_ledger_validation")}
                for row in architecture_audits
            ],
            "speedups": pairwise_speedups({
                row.get("architecture"): score_audit(row, key)
                for row in architecture_audits
                if score_audit(row, key).get("comparison_eligible") is True
            }),
        },
        "v2_repeat_runs": [
            {**score, "experiment": audit.get("experiment"),
             "baseline_commit": audit.get("baseline_commit"),
             "package_sha256": audit.get("package_sha256"),
             "corpus_manifest_sha256": audit.get("corpus_manifest_sha256"),
             "manifest_content_validation": audit.get("manifest_content_validation"),
             "path_ledger_validation": audit.get("path_ledger_validation"),
             "filesystem_inventory_validation": audit.get("filesystem_inventory_validation")}
            for audit, score in zip(repeat_audits, repeat_scores)
        ],
        "experiment_c_concurrency": concurrency_summary(audits, scores),
        "scoring_method": (
            "Mechanical file-basename/SEC and narrow claim keyword mapping against evaluator labels; "
            "scores require manifest-complete routing and full Discovery analysis of every routed Y/bypass file. "
            "Whole-scope Discovery coverage is reported separately so Triage N is never counted as reviewed."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "eligible_audits": sum(x.get("comparison_eligible", False) for x in scores),
                      "audits": len(scores)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
