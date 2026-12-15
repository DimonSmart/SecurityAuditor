from __future__ import annotations

import unittest

from evaluate_results import concurrency_summary, pairwise_speedups, score_audit


class PairwiseSpeedupTests(unittest.TestCase):
    def test_triage_ablation_is_reported_without_v1(self):
        eligible = {
            "v2-no-triage": {"elapsed_seconds": 1673.921},
            "v2-triage": {"elapsed_seconds": 3723.429},
        }

        paired = pairwise_speedups(eligible)

        self.assertAlmostEqual(paired["no_triage_over_triage_speedup"], 0.4496, places=4)
        self.assertNotIn("v1_over_v2-triage_speedup", paired)

    def test_v1_speedups_are_added_when_a_complete_baseline_exists(self):
        eligible = {
            "v1": {"elapsed_seconds": 7200.0},
            "v2-no-triage": {"elapsed_seconds": 1600.0},
            "v2-triage": {"elapsed_seconds": 3200.0},
        }

        paired = pairwise_speedups(eligible)

        self.assertEqual(paired["v1_over_v2-no-triage_speedup"], 4.5)
        self.assertEqual(paired["v1_over_v2-triage_speedup"], 2.25)
        self.assertEqual(paired["no_triage_over_triage_speedup"], 0.5)

    def test_integrated_triage_speedups_compare_against_both_architectures(self):
        eligible = {
            "v2-no-triage": {"elapsed_seconds": 900.0},
            "v2-triage": {"elapsed_seconds": 1200.0},
            "v2-integrated-triage": {"elapsed_seconds": 600.0},
        }

        paired = pairwise_speedups(eligible)

        self.assertEqual(paired["integrated_over_no_triage_speedup"], 1.5)
        self.assertEqual(paired["integrated_over_separate_triage_speedup"], 2.0)

    def test_route_ledger_incompleteness_blocks_quality_scoring(self):
        record = {
            "benchmark_findings": [],
            "benchmark_metrics": {"coverage_complete": True, "agent_launches_total": 1},
            "pipeline_completed": True,
            "discovery_scope_coverage_complete": True,
            "routing_complete": False,
            "discovery_analysis_complete": True,
        }

        scored = score_audit(record, {"issues": [], "adjudication": {"expected_confirmed_issue_ids": []}})

        self.assertFalse(scored["comparison_eligible"])

    def test_root_coverage_claim_does_not_count_triage_n_as_discovery(self):
        record = {
            "architecture": "v2-integrated-triage",
            "corpus_file_count": 250,
            "expected_eligible_file_count": 250,
            "benchmark_findings": [{"sec": "SEC-001", "files": ["app.py"],
                                     "claim": "unsafe behavior", "verifier_status": "unresolved"}],
            "benchmark_metrics": {
                "coverage_complete": True,
                "discovery_full_files": 18,
                "discovery_partial_files": 0,
                "discovery_unreviewed_files": 0,
                "triage_y": 17,
                "triage_n": 232,
                "triage_bypassed_files": 1,
                "agent_launches_total": 39,
            },
            "pipeline_completed": True,
            "discovery_scope_coverage_complete": True,
            "routing_complete": True,
            "discovery_analysis_complete": True,
            "llm_process_exit_code": 0,
        }
        key = {
            "issues": [{"id": "seed-1", "candidate_sec": ["SEC-001"], "files": ["app.py"]}],
            "adjudication": {"expected_confirmed_issue_ids": ["seed-1"]},
        }

        scored = score_audit(record, key)

        self.assertTrue(scored["comparison_eligible"])
        self.assertTrue(scored["discovery_scope_coverage_complete"])
        self.assertFalse(scored["whole_scope_discovery_complete"])
        self.assertTrue(scored["reported_coverage_complete"])
        self.assertEqual(scored["candidate_detection_recall"], 1.0)


class ConcurrencySummaryTests(unittest.TestCase):
    def test_incomplete_level_is_not_given_a_speedup(self):
        records = [
            {"experiment": "B", "architecture": "v2-triage", "parallelism": 1,
             "elapsed_seconds": 100, "benchmark_metrics": {}, "usage": {}},
            {"experiment": "C", "architecture": "v2-triage", "parallelism": 2,
             "elapsed_seconds": 50, "benchmark_metrics": {}, "usage": {}},
            {"experiment": "C", "architecture": "v2-triage", "parallelism": 4,
             "elapsed_seconds": 25, "benchmark_metrics": {}, "usage": {}},
        ]
        scores = [
            {"comparison_eligible": True, "candidate_detection_recall": 1.0, "recall": 0.0,
             "candidate_count": 1, "confirmed_candidate_count": 0, "false_positive_count": 0},
            {"comparison_eligible": False, "candidate_detection_recall": None, "recall": None,
             "candidate_count": 1, "confirmed_candidate_count": 0, "false_positive_count": 0},
            {"comparison_eligible": True, "candidate_detection_recall": 1.0, "recall": 0.0,
             "candidate_count": 1, "confirmed_candidate_count": 0, "false_positive_count": 0},
        ]

        result = concurrency_summary(records, scores)

        self.assertEqual(result["runs"][0]["speedup_vs_p1"], 1.0)
        self.assertIsNone(result["runs"][1]["speedup_vs_p1"])
        self.assertEqual(result["runs"][2]["speedup_vs_p1"], 4.0)


if __name__ == "__main__":
    unittest.main()
