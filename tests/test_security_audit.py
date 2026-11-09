import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_records as records
import security_audit as launcher


class NativeAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.target = self.base / "target"
        (self.target / "Controllers").mkdir(parents=True)
        (self.target / "Controllers" / "OrdersController.cs").write_text(
            "public class OrdersController {\n"
            "  public Task<Order> GetOrder(int id) => service.GetOrder(id);\n"
            "}\n", encoding="utf-8")
        self.run = records.init(self.target, self.base / "runs")

    def discovery(self):
        return {
            "category": "authentication",
            "scope": "Controllers HTTP handlers",
            "searched": ["Controllers/OrdersController.cs"],
            "complete_for_scope": True,
            "limitations": [],
            "candidates": [{
                "file": "Controllers/OrdersController.cs",
                "line": 2, "symbol": "OrdersController.GetOrder",
                "check_ids": ["SEC-001", "SEC-004"],
                "reason": "No ownership guard was apparent at the entry point"
            }]
        }

    def record_candidate(self):
        records.record(self.run, "discovery", "auth-controllers", self.discovery())
        return next(iter(records.all_candidates(self.run)))

    def test_rules_include_all_74_checks(self):
        self.assertEqual(len([f"SEC-{i:03}" for i in range(1, 75)
                              if records.CHECK.fullmatch(f"SEC-{i:03}")]), 74)
        self.assertFalse(records.CHECK.fullmatch("SEC-075"))
        self.assertFalse(records.CHECK.fullmatch("SEC-000"))
        checklist = (ROOT / "rules/security-code-audit-checklist.md").read_text()
        for i in range(1, 75):
            self.assertIn(f"SEC-{i:03}", checklist)

    def test_native_agent_configs_are_valid(self):
        paths = list((ROOT / ".codex" / "agents").glob("security_*.toml"))
        self.assertGreaterEqual(len(paths), 14)
        names = set()
        for path in paths:
            parsed = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(parsed["name"])
            self.assertTrue(parsed["description"])
            self.assertTrue(parsed["developer_instructions"])
            self.assertNotIn("model", parsed)
            self.assertNotIn("model_provider", parsed)
            names.add(parsed["name"])
        self.assertIn("security_investigator", names)
        self.assertIn("security_verifier", names)
        self.assertIn("security_map", names)
        self.assertEqual(len(names), len(paths))

    def test_skill_discovery_symlink(self):
        skill = ROOT / ".agents" / "skills" / "security-audit" / "SKILL.md"
        self.assertTrue(skill.is_file())
        self.assertEqual(
            skill.resolve(), (ROOT / "skills" / "security-audit" / "SKILL.md").resolve())

    def test_discovery_to_investigation_to_verification(self):
        candidate_id = self.record_candidate()
        self.assertTrue(candidate_id.startswith("C-"))
        investigation = {
            "candidate_id": candidate_id,
            "status": "suspected",
            "trace": "Controller calls service by arbitrary id; access control must be verified.",
            "evidence": [{"file": "Controllers/OrdersController.cs", "line": 2,
                          "reason": "Uses user-supplied identifier"}],
            "requested_files": []
        }
        records.record(self.run, "investigation", candidate_id, investigation)
        records.record(self.run, "verification", candidate_id, {
            "candidate_id": candidate_id, "status": "needs_verification",
            "severity": "medium", "reason": "Missing service code prevents verification.",
            "evidence": []
        })
        text = records.report(self.run).read_text()
        self.assertIn(candidate_id, text)
        self.assertIn("needs_verification", text)
        self.assertIn("not_started", text)
        self.assertIn("No check is automatically marked", text)

    def test_record_rejects_invalid_paths_and_check_ids(self):
        discovery = self.discovery()
        discovery["candidates"][0]["file"] = "../secret.cs"
        with self.assertRaisesRegex(ValueError, "escapes"):
            records.record(self.run, "discovery", "bad", discovery)
        discovery = self.discovery()
        discovery["candidates"][0]["check_ids"] = ["SEC-999"]
        with self.assertRaisesRegex(ValueError, "SEC"):
            records.record(self.run, "discovery", "bad", discovery)

    def test_verification_requires_investigation(self):
        candidate_id = self.record_candidate()
        with self.assertRaisesRegex(ValueError, "prior investigation"):
            records.record(self.run, "verification", candidate_id, {
                "candidate_id": candidate_id, "status": "confirmed", "severity": "high",
                "reason": "Potential bypass", "evidence": [
                    {"file": "Controllers/OrdersController.cs", "line": 2,
                     "reason": "Unchecked id"}]
            })

    def test_deterministic_candidate_id_and_no_duplicate_write(self):
        candidate = self.record_candidate()
        records.record(self.run, "discovery", "auth-controllers", self.discovery())
        self.assertEqual(candidate, next(iter(records.all_candidates(self.run))))
        changed = self.discovery()
        changed["scope"] = "Other scope"
        with self.assertRaisesRegex(ValueError, "already exists"):
            records.record(self.run, "discovery", "auth-controllers", changed)

    def test_legacy_run_rejected_without_deletion(self):
        old = self.base / "old"
        old.mkdir()
        (old / "manifest.json").write_text(json.dumps({
            "version": 1, "repo": str(self.target), "task_count": 14638
        }))
        (old / "tasks.sqlite3").write_bytes(b"legacy")
        with self.assertRaisesRegex(ValueError, "Legacy"):
            records.manifest(old)
        self.assertTrue((old / "tasks.sqlite3").exists())

    def test_report_contains_uninvestigated_candidates(self):
        candidate_id = self.record_candidate()
        text = records.report(self.run).read_text()
        self.assertIn(candidate_id, text)
        self.assertIn("Not investigated: 1", text)

    def test_discovery_prompt_has_no_investigator_dispatch(self):
        prompt = launcher.build_prompt(self.target, self.run, 15, "discovery")
        self.assertIn("DISCOVERY ONLY", prompt)
        self.assertIn("Do NOT dispatch investigator", prompt)
        self.assertNotIn("investigate candidate paths", prompt)
        self.assertIn("NEVER supply justification or sandbox_permissions", prompt)

    def test_full_prompt_includes_verification(self):
        prompt = launcher.build_prompt(self.target, self.run, 60, "full")
        self.assertIn("MODE: FULL", prompt)
        self.assertIn("independently verify", prompt)
        self.assertNotIn("DISCOVERY ONLY", prompt)

    def test_native_agents_never_request_escalated_shell_calls(self):
        for path in (ROOT / ".codex" / "agents").glob("security_*.toml"):
            cfg = tomllib.loads(path.read_text(encoding="utf-8"))
            instructions = cfg["developer_instructions"]
            self.assertIn("justification", instructions)
            self.assertIn("sandbox_permissions", instructions)
            self.assertIn("NEVER request require_escalated", instructions)

    def test_slow_local_model_has_longer_mode_specific_budgets(self):
        import argparse
        from unittest.mock import patch
        with patch.object(sys, "argv", ["audit", "scan", "--repo", str(self.target), "--mode", "discovery"]):
            _, args = launcher.arguments()
        self.assertIsNone(args.minutes)
        self.assertEqual(launcher.default_minutes("discovery"), 120)
        self.assertEqual(launcher.default_minutes("full"), 180)

    def test_bounded_outline_in_root_prompt(self):
        outline = {"projects_total": 1, "source_files": 300,
                   "projects": ["src/Api/Api.csproj"], "areas": [{"path": "src/Api"}]}
        prompt = launcher.build_prompt(self.target, self.run, 120, "discovery", outline)
        self.assertIn("src/Api/Api.csproj", prompt)
        self.assertIn("Do NOT start with 'rg --files'", prompt)
        self.assertIn("at most 25 paths", prompt)
        self.assertIn("persist its result BEFORE", prompt)

    def test_launcher_has_no_grid_scheduler(self):
        path = ROOT / "scripts" / "security_audit.py"
        source = path.read_text()
        self.assertNotIn("for unit in units", source)
        self.assertNotIn("task_seconds", source)
        self.assertIn("agents.enabled=true", source)
        self.assertIn("--local-provider", source)
        self.assertIn("model_provider", source)


if __name__ == "__main__":
    unittest.main()
