from __future__ import annotations

import unittest

from evaluate_results import concurrency_summary, pairwise_speedups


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
