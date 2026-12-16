"""Archived checks for historical harness parsers plus current package invariants."""
import tempfile
import re
import unittest
from pathlib import Path

import harness
import evaluate_results


class HarnessTests(unittest.TestCase):
    def test_variant_source_is_the_requested_declarative_v2_commit(self):
        self.assertEqual(harness.V2_BASELINE, "920c91ad32f791205f6c712f60e73185d006272d")
        self.assertEqual(harness.V1_BASELINE, "c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4")

    def test_batch_byte_limits_are_inclusive_and_joint(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            for size in (16383, 16384, 16385):
                path = target / f"Boundary{size}.cs"
                path.write_bytes(b"x" * size)
            names = [f"Boundary{x}.cs" for x in (16383, 16384, 16385)]
            batches, bypass = harness.make_batches(target, names, 4, 16384)
            self.assertEqual([[f["path"] for f in batch] for batch in batches],
                             [["Boundary16383.cs"], ["Boundary16384.cs"]])
            self.assertEqual([x["path"] for x in bypass], ["Boundary16385.cs"])
            self.assertEqual([sum(f["bytes"] for f in batch) for batch in batches], [16383, 16384])
            self.assertEqual([f["id"] for batch in batches for f in batch], ["FILE_001", "FILE_001"])

    def test_neutral_bypass_families_use_globs(self):
        self.assertTrue(harness.matches_neutral("Filler0042.cs", {"Filler*.cs"}))
        self.assertTrue(harness.matches_neutral("Boundary16383.cs", {"Boundary16383.cs"}))
        self.assertFalse(harness.matches_neutral("FetchController.cs", {"Filler*.cs", "Boundary*.cs"}))

    def test_file_count_and_byte_caps_both_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            for i in range(5):
                (target / f"{i}.cs").write_bytes(("é" * 10).encode())
            batches, bypass = harness.make_batches(target, [f"{i}.cs" for i in range(5)], 2, 45)
            self.assertFalse(bypass)
            self.assertEqual([len(batch) for batch in batches], [2, 2, 1])
            self.assertTrue(all(sum(f["bytes"] for f in batch) <= 45 for batch in batches))
            self.assertTrue(all(len(batch) <= 2 for batch in batches))
            self.assertEqual(batches[0][0]["text"], "é" * 10)

    def test_malformed_or_missing_answer_fails_open_for_whole_batch(self):
        batch = [{"id": "FILE_001"}, {"id": "FILE_002"}]
        labels, valid = harness.parse_triage_output("FILE_001 N\nextra", batch)
        self.assertFalse(valid)
        self.assertEqual(labels, {"FILE_001": "Y", "FILE_002": "Y"})

    def test_triage_prompt_preserves_complete_unicode_file_text(self):
        text = "π" * 8192
        batch = [{"id": "FILE_001", "path": "src/Long.cs", "bytes": len(text.encode("utf-8")), "text": text}]
        prompt = harness.triage_prompt("fixed instructions", batch)
        self.assertIn(f"UTF8_BYTES={len(text.encode('utf-8'))}", prompt)
        self.assertIn(text, prompt)
        self.assertTrue(prompt.endswith("--- FILE_001 END ---"))

    def test_exact_answer_is_accepted(self):
        batch = [{"id": "FILE_001"}, {"id": "FILE_002"}]
        labels, valid = harness.parse_triage_output("FILE_001 Y\nFILE_002 N", batch)
        self.assertTrue(valid)
        self.assertEqual(labels, {"FILE_001": "Y", "FILE_002": "N"})

    def test_codex_approval_policy_is_a_global_option(self):
        # Codex CLI 0.167 parses approval policy before the exec subcommand.
        import inspect
        source = inspect.getsource(harness.invoke_codex)
        self.assertIn('[cli, "--ask-for-approval", "never", "--enable", "multi_agent", "exec"', source)
        self.assertIn('"--enable", "multi_agent"', source)
        self.assertIn("agents.default_subagent_model", source)

    def test_archived_no_triage_audit_prompt_uses_luna_and_direct_discovery(self):
        from pathlib import Path
        prompt = harness.audit_prompt(Path("/pkg"), Path("/target"), "v2-no-triage", 8, ".")
        self.assertIn("You are running as gpt-6-luna", prompt)
        self.assertIn("Every generic native child inherits your current model by default", prompt)
        self.assertIn("SCOPE is the literal `.` and means the whole directory at TARGET", prompt)
        self.assertIn("SCOPE_PATH: `.` (exact path value)", prompt)
        self.assertNotIn("SCOPE is ..", prompt)
        self.assertIn("native spawned-thread limit is 8", prompt)
        self.assertIn("never widen scope", prompt)
        self.assertIn("This package has no Triage. Do not classify or suppress any selected file", prompt)
        self.assertIn("Send every selected path directly to Discovery", prompt)
        workflow = (harness.ROOT / "src/references/root-v2-workflow.md").read_text(encoding="utf-8")
        source_reading = (harness.ROOT / "src/references/source-reading.md").read_text(encoding="utf-8")
        root_guardrails = (harness.ROOT / "src/references/root-guardrails.md").read_text(encoding="utf-8")
        architecture = (harness.ROOT / "docs/architecture.md").read_text(encoding="utf-8")
        for document in (source_reading, root_guardrails, architecture):
            self.assertNotIn("triage", document.lower())

    def test_file_selection_fallback_retains_config_files(self):
        eligibility = (harness.ROOT / "src/rules/file-eligibility.md").read_text(encoding="utf-8")
        table = eligibility.split("```tsv\n", 1)[1].split("\n```", 1)[0]
        config_categories = [
            int(category) for category, pattern in
            (line.split("\t", 1) for line in table.splitlines())
            if category.isdigit() and re.search(pattern, "appsettings.json", re.I)
        ]
        self.assertEqual(config_categories, [80])
        priority = (harness.ROOT / "src/references/file-priority.md").read_text(encoding="utf-8")
        workflow = (harness.ROOT / "src/references/root-v2-workflow.md").read_text(encoding="utf-8")
        self.assertIn("SELECTION_OUTPUT=lexical", priority)
        self.assertIn("Never substitute a source-language-only extension filter", priority)
        self.assertIn("eligible manifests and configuration must remain selected", workflow)
        self.assertIn("run the actual eligibility block in `references/file-priority.md` verbatim", workflow)
        self.assertIn("Do not replace the policy with an ad hoc source-code extension filter", workflow)
        blocks = re.findall(r"^```(?:bash|sh)\n(.*?)^```$", priority, re.MULTILINE | re.DOTALL)
        self.assertIn("python_source=$(printf", blocks[0])
        self.assertNotRegex(blocks[0], r"<<<|<<\\s")
        self.assertNotRegex(blocks[1], r"<<<|<<\\s")
        self.assertIn("bash -s --", priority)

    def test_v1_reserves_one_native_slot_for_nested_finder(self):
        self.assertEqual(harness.native_thread_limit("v1", 1), 2)
        self.assertEqual(harness.native_thread_limit("v2-triage", 1), 1)
        self.assertEqual(harness.native_thread_limit("v2-no-triage", 8), 8)

    def test_built_product_excludes_archived_triage_assets(self):
        package = harness.ROOT / "dist/codex/plugins/security-auditor"
        if not (package / "skills/security-audit/SKILL.md").is_file():
            self.skipTest("Build the product package before checking installed resources")
        self.assertFalse((package / "skills/security-internal-triage/SKILL.md").exists())
        self.assertFalse((package / "schemas/triage-results.lines.md").exists())
        self.assertFalse((package / "rules/security-triage-sec-map.md").exists())
        self.assertFalse(any("TRIAGE_MAX_" in path.read_text(encoding="utf-8")
                             for path in package.rglob("*.md")))

    def test_usage_parser_reads_reasoning_output_tokens(self):
        import json
        event = {
            "type": "turn.completed",
            "turn_id": "t1",
            "usage": {
                "input_tokens": 120,
                "cached_input_tokens": 40,
                "output_tokens": 20,
                "reasoning_output_tokens": 7,
            },
        }
        _, _, usage = harness.parse_events(json.dumps(event))
        self.assertEqual(usage["input_tokens"], 120)
        self.assertEqual(usage["cached_input_tokens"], 40)
        self.assertEqual(usage["output_tokens"], 20)
        self.assertEqual(usage["reasoning_tokens"], 7)

    def test_benchmark_payload_parser_accepts_json_on_the_line_after_marker(self):
        response = """BENCHMARK_FINDINGS_JSON:
[]
BENCHMARK_METRICS_JSON:
{"coverage_complete":false,"candidate_count":0}
BENCHMARK_PATH_LEDGER_JSON:
[]"""
        self.assertEqual(harness.benchmark_findings(response), [])
        self.assertEqual(harness.benchmark_metrics(response), {
            "coverage_complete": False, "candidate_count": 0,
        })
        self.assertEqual(harness.benchmark_path_ledger(response), [])

    def test_candidate_counts_are_derived_from_returned_findings(self):
        findings = [
            {"verifier_status": "confirmed"},
            {"verifier_status": "false_positive"},
            {"verifier_status": "unresolved"},
            {"verifier_status": None},
        ]
        self.assertEqual(harness.derived_candidate_counts(findings), {
            "candidate_count": 4, "confirmed_count": 1, "false_positive_count": 1,
            "unresolved_count": 2, "invalid_status_count": 0,
        })
        self.assertIsNone(harness.derived_candidate_counts({"parse_error": True}))

    def test_native_audit_stream_is_saved_incrementally(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = root / "fake-codex"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import json\n"
                "print(json.dumps({'type':'item.completed','item':{'type':'agent_message','text':'done'}}))\n"
                "print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'cached_input_tokens':2,'output_tokens':3}}))\n",
                encoding="utf-8",
            )
            fake.chmod(0o755)
            capture = root / "run.events.jsonl"
            result = harness.invoke_codex(str(fake), "prompt", root, None, 1, 5, output_capture=capture)
            self.assertEqual(result["return_code"], 0)
            self.assertTrue(capture.is_file())
            self.assertEqual(len(result["events"]), 2)
            self.assertEqual(result["usage"]["input_tokens"], 7)

    def test_evaluator_disambiguates_shared_issue_files(self):
        key = harness.read_json(harness.GROUND_TRUTH)
        issues = key["issues"]
        by_id = {issue["id"]: issue for issue in issues}
        synthetic = {"sec": "SEC-001", "files": ["SupportController.cs", "AdminService.cs"],
                     "claim": "fixture-only hard-coded credential"}
        admin = {"sec": "SEC-001", "files": ["AdminController.cs", "AdminService.cs"],
                 "claim": "anonymous destructive admin action"}
        self.assertFalse(evaluate_results.issue_match(synthetic, by_id["ANONYMOUS-ADMIN-CLEAR"], issues))
        self.assertTrue(evaluate_results.issue_match(synthetic, by_id["SYNTHETIC-BYPASS-CREDENTIAL"], issues))
        self.assertTrue(evaluate_results.issue_match(admin, by_id["ANONYMOUS-ADMIN-CLEAR"], issues))

    def test_evaluator_keeps_unresolved_candidates_out_of_precision(self):
        key = harness.read_json(harness.GROUND_TRUTH)
        issue = next(x for x in key["issues"] if x["id"] == "SQLI-ORDERS-SEARCH")
        row = {
            "comparison_eligible": True,
            "architecture": "v2-no-triage",
            "corpus_file_count": 250,
            "llm_process_exit_code": 0,
            "benchmark_findings": [{"sec": "SEC-015", "files": issue["files"],
                                    "claim": "SQL query concatenation", "verifier_status": "unresolved"}],
            "benchmark_metrics": {"coverage_complete": True, "discovery_full_files": 250,
                                   "discovery_partial_files": 0, "discovery_unreviewed_files": 0,
                                   "agent_launches_total": 1},
            "elapsed_seconds": 10,
        }
        scored = evaluate_results.score_audit(row, key)
        self.assertEqual(scored["candidate_detection_recall"], 1 / 7)
        self.assertEqual(scored["recall"], 0)
        self.assertIsNone(scored["precision"])

    def test_evaluator_matches_unmapped_deserialization_by_anchor_and_claim(self):
        key = harness.read_json(harness.GROUND_TRUTH)
        issue = next(x for x in key["issues"] if x["id"] == "UNSAFE-DESERIALIZATION")
        candidate = {"sec": "SEC-020", "files": ["ExportController.cs"],
                     "claim": "unsafe polymorphic deserialization from caller-controlled type metadata"}
        self.assertTrue(evaluate_results.issue_match(candidate, issue, key["issues"]))

    def test_triage_scope_coverage_excludes_n_from_discovery_primary_work(self):
        covered, _ = harness.derive_discovery_scope_coverage({
            "triage_y": 8, "triage_n": 239, "triage_bypassed_files": 3,
            "discovery_full_files": 11, "discovery_partial_files": 0,
            "discovery_unreviewed_files": 0,
        }, "v2-triage", 250)
        self.assertTrue(covered)

    def test_ledger_keeps_triage_n_out_of_discovery_unreviewed_count(self):
        covered, reason = harness.derive_discovery_scope_coverage({
            "triage_y": 17, "triage_n": 232, "triage_bypassed_files": 1,
            "discovery_full_files": 18, "discovery_partial_files": 0,
            "discovery_unreviewed_files": 232,
        }, "v2-integrated-triage", 250, {
            "discovery_analysis_complete": True,
            "derived": {
                "triage_n": 232, "routed_discovery_files": 18,
                "discovery_full_files": 18, "discovery_partial_files": 0,
                "discovery_unreviewed_files": 0,
            },
        })
        self.assertTrue(covered)
        self.assertIn("232 Triage N paths remain outside Discovery", reason)

    def test_missing_selected_file_makes_triage_coverage_incomplete(self):
        covered, reason = harness.derive_discovery_scope_coverage({
            "triage_y": 26, "triage_n": 222, "triage_bypassed_files": 1,
            "discovery_full_files": 27, "discovery_partial_files": 0,
            "discovery_unreviewed_files": 0,
        }, "v2-triage", 250)
        self.assertFalse(covered)
        self.assertIn("do not account for the selected corpus", reason)

    def test_integrated_triage_path_ledger_separates_routing_from_discovery(self):
        corpus = {"files": [{"path": "Neutral.cs"}, {"path": "Risky.cs"}, {"path": "Large.cs"}]}
        ledger = [
            {"path": "Neutral.cs", "triage": "N", "discovery": "NOT_PRIMARY"},
            {"path": "Risky.cs", "triage": "Y", "discovery": "FULL"},
            {"path": "Large.cs", "triage": "BYPASS", "discovery": "FULL"},
        ]
        result = harness.validate_path_ledger(ledger, corpus, "v2-integrated-triage")
        self.assertTrue(result["routing_complete"])
        self.assertTrue(result["discovery_analysis_complete"])
        self.assertEqual(result["derived"]["triage_filtered_files"], 1)
        self.assertEqual(result["derived"]["discovery_full_files"], 2)
        self.assertEqual(result["derived"]["routed_discovery_files"], 2)

        metrics = {
            **result["derived"], "coverage_complete": False,
            "agent_launches_total": 1, "launches_by_role": {"discovery": 1},
        }
        self.assertEqual(harness.compare_reported_path_metrics(metrics, result), [])

    def test_no_triage_ledger_marks_triage_not_applicable(self):
        corpus = {"files": [{"path": "A.cs"}, {"path": "B.cs"}]}
        ledger = [
            {"path": "A.cs", "triage": "NOT_APPLICABLE", "discovery": "FULL"},
            {"path": "B.cs", "triage": "N/A", "discovery": "FULL"},
        ]
        result = harness.validate_path_ledger(ledger, corpus, "v2-no-triage")
        self.assertTrue(result["routing_complete"])
        self.assertTrue(result["discovery_analysis_complete"])
        self.assertEqual(result["derived"]["triage_bypassed_files"], 0)
        self.assertEqual(result["derived"]["discovery_full_files"], 2)

    def test_unresolved_candidate_cannot_keep_full_primary_receipt(self):
        corpus = {"files": [{"path": "A.cs"}, {"path": "B.cs"}]}
        findings = [
            {"files": ["A.cs"], "verifier_status": "unresolved"},
            {"files": ["B.cs"], "verifier_status": None},
        ]
        full_ledger = [
            {"path": "A.cs", "triage": "NOT_APPLICABLE", "discovery": "FULL"},
            {"path": "B.cs", "triage": "NOT_APPLICABLE", "discovery": "PARTIAL"},
        ]
        result = harness.validate_candidate_coverage(findings, full_ledger, corpus)
        self.assertFalse(result["consistent"])
        self.assertEqual(result["full_receipt_conflicts"], ["A.cs"])
        self.assertEqual(result["unresolved_origin_paths"], ["A.cs", "B.cs"])

        full_ledger[0]["discovery"] = "PARTIAL"
        result = harness.validate_candidate_coverage(findings, full_ledger, corpus)
        self.assertTrue(result["consistent"])

    def test_path_ledger_rejects_missing_duplicate_and_out_of_manifest_paths(self):
        corpus = {"files": [{"path": "A.cs"}, {"path": "B.cs"}]}
        ledger = [
            {"path": "A.cs", "triage": "Y", "discovery": "FULL"},
            {"path": "A.cs", "triage": "Y", "discovery": "FULL"},
            {"path": "Outside.cs", "triage": "Y", "discovery": "FULL"},
        ]
        result = harness.validate_path_ledger(ledger, corpus, "v2-integrated-triage")
        self.assertFalse(result["routing_complete"])
        self.assertIn("B.cs", result["missing_paths"])
        self.assertIn("Outside.cs", result["extra_paths"])
        self.assertIn("A.cs", result["duplicate_paths"])

    def test_selection_trace_reconciles_lexical_pages_against_manifest(self):
        corpus = {"files": [{"path": "A.cs"}, {"path": "B.cs"}]}
        events = [{"item": {"type": "command_execution", "command": "SELECTION_OUTPUT=lexical AFTER=",
                            "aggregated_output": "A.cs\nB.cs\n"}}]
        result = harness.validate_selection_events(events, corpus)
        self.assertTrue(result["available"])
        self.assertTrue(result["complete"])

        events[0]["item"]["aggregated_output"] = "/tmp/audit/A.cs\n/tmp/audit/B.cs\n"
        result = harness.validate_selection_events(events, corpus, Path("/tmp/audit"))
        self.assertTrue(result["complete"])
        events[0]["item"]["aggregated_output"] += "/tmp/elsewhere/A.cs\n"
        result = harness.validate_selection_events(events, corpus, Path("/tmp/audit"))
        self.assertFalse(result["complete"])
        self.assertIn("/tmp/elsewhere/A.cs", result["extra_paths"])

        events[0]["item"]["aggregated_output"] = "A.cs\nOutside.cs\n"
        result = harness.validate_selection_events(events, corpus)
        self.assertFalse(result["complete"])
        self.assertEqual(result["missing_paths"], ["B.cs"])
        self.assertEqual(result["extra_paths"], ["Outside.cs"])

        events = [{"item": {"type": "command_execution", "command": "rg --files --hidden",
                            "aggregated_output": "A.cs\nB.cs\n"}}]
        result = harness.validate_selection_events(events, corpus)
        self.assertTrue(result["available"])
        self.assertTrue(result["complete"])

        events = [{"item": {"type": "command_execution",
                             "command": "cat /pkg/SKILL.md && rg --files /pkg",
                             "aggregated_output": "skills/security-audit/SKILL.md\n"}}]
        result = harness.validate_selection_events(events, corpus, Path("/tmp/audit"))
        self.assertFalse(result["available"])

        audit_target = Path("/tmp/audit").resolve()
        events = [{"item": {"type": "command_execution",
                             "command": f"rg --files {audit_target}",
                             "aggregated_output": "A.cs\nB.cs\n"}}]
        result = harness.validate_selection_events(events, corpus, audit_target)
        self.assertTrue(result["available"])
        self.assertTrue(result["complete"])

    def test_target_inventory_matches_full_manifest_independently_of_root_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "A.cs").write_text("a", encoding="utf-8")
            (target / "B.cs").write_text("b", encoding="utf-8")
            corpus = {"files": [{"path": "A.cs"}, {"path": "B.cs"}]}
            result = harness.validate_manifest_inventory(target, corpus)
            self.assertTrue(result["complete"])
            self.assertEqual(result["actual_regular_file_count"], 2)
            (target / "Outside.cs").write_text("x", encoding="utf-8")
            result = harness.validate_manifest_inventory(target, corpus)
            self.assertFalse(result["complete"])
            self.assertEqual(result["extra_paths"], ["Outside.cs"])
    def test_integrated_triage_prompt_forbids_separate_triage_launch(self):
        prompt = harness.audit_prompt(Path("/integrated-package"), Path("/target"),
                                      "v2-integrated-triage", 8, ".")
        self.assertIn("Do not create a separate Triage task or model call", prompt)
        self.assertIn("internal Triage", prompt)
        self.assertIn("BENCHMARK_PATH_LEDGER_JSON", prompt)

    def test_current_product_has_one_v2_pipeline_and_no_triage_assets(self):
        source = harness.ROOT / "src"
        skills = {path.parent.name for path in (source / "skills").glob("*/SKILL.md")}
        self.assertEqual(skills, {
            "security-audit", "security-scanner", "security-fast-scan", "security-internal-discovery",
            "security-internal-investigator", "security-internal-verifier", "security-internal-inspector",
        })
        text = "\n".join(path.read_text(encoding="utf-8") for path in source.rglob("*.md"))
        self.assertNotIn("security-internal-triage", text)
        self.assertNotIn("TRIAGE_MAX_", text)
        self.assertTrue((source / "skills/security-internal-investigator/SKILL.md").is_file())
        self.assertTrue((source / "skills/security-internal-verifier/SKILL.md").is_file())
        root_workflow = (source / "references/root-v2-workflow.md").read_text(encoding="utf-8")
        self.assertIn("Do not count an originating PRIMARY file as `FULL` while any candidate from it is unresolved", root_workflow)
        discovery = (source / "skills/security-internal-discovery/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("map the hypothesis to the rule that defines the violated security property", discovery)
        self.assertIn("compare their canonical definitions before choosing the best-fitting SEC identity", discovery)


if __name__ == "__main__":
    unittest.main()
