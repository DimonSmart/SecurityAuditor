import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("security_audit", ROOT / "scripts" / "security_audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SecurityAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "Controllers").mkdir()
        (self.root / "Controllers" / "OrdersController.cs").write_text(
            "public class OrdersController {\n"
            " public object GetOrder(int id) => repository.GetById(id);\n"
            "}\n", encoding="utf-8")
        (self.root / "Services").mkdir()
        (self.root / "Services" / "OrderRepository.cs").write_text(
            "public class OrderRepository { public object GetById(int id) => null; }\n",
            encoding="utf-8")

    def test_catalog_is_exact_and_complete(self):
        checks = audit.catalog()
        self.assertEqual(len(checks), 74)
        self.assertEqual(set(checks), {f"SEC-{i:03}" for i in range(1, 75)})
        self.assertEqual(checks["SEC-004"]["category"], 1)
        self.assertEqual(checks["SEC-059"]["category"], 8)

    def test_safe_path_rejects_escape_and_symlinks(self):
        self.assertIsNone(audit.safe_path(self.root, "../secret.txt"))
        self.assertIsNone(audit.safe_path(self.root, "/etc/passwd"))
        self.assertIsNotNone(audit.safe_path(self.root, "Controllers/OrdersController.cs"))
        try:
            (self.root / "link.cs").symlink_to(self.root / "Controllers" / "OrdersController.cs")
        except (OSError, NotImplementedError):
            return
        self.assertIsNone(audit.safe_path(self.root, "link.cs"))

    def test_excludes_generated_and_oversized(self):
        (self.root / "bin").mkdir()
        (self.root / "bin" / "Generated.cs").write_text("secret", encoding="utf-8")
        (self.root / ".env").write_text("CREDENTIAL=private", encoding="utf-8")
        files = audit.tracked_files(self.root)
        self.assertNotIn("bin/Generated.cs", files)
        self.assertNotIn(".env", files)
        self.assertIn("Controllers/OrdersController.cs", files)

    def test_planning_and_coverage_include_all_checks(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        tasks = audit.read_json(run / "tasks.json")
        self.assertTrue(tasks)
        self.assertTrue(all(1 <= len(t["checks"]) <= 2 for t in tasks))
        self.assertTrue(all(t["state"] == "pending" for t in tasks))
        coverage = audit.read_json(run / "coverage.json")
        self.assertEqual(len(coverage), 74)
        self.assertTrue(any(c["status"] == "not_assessed" for c in coverage))
        self.assertNotIn("N/A", {c["status"] for c in coverage})

    def test_changed_source_blocks_resume(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        audit.ensure_snapshot(run, self.root)
        (self.root / "Controllers" / "OrdersController.cs").write_text("changed\n")
        with self.assertRaisesRegex(ValueError, "changed since planning"):
            audit.ensure_snapshot(run, self.root)

    def test_finding_validation_requires_real_line(self):
        task = {"checks": ["SEC-004"]}
        good = {
            "status": "completed", "requested_files": [],
            "findings": [{
                "check_id": "SEC-004", "title": "Missing ownership check",
                "severity": "high", "file": "Controllers/OrdersController.cs",
                "line": 2, "evidence": "Unscoped order lookup",
                "impact": "Can leak another user's order",
                "remediation": "Authorize each order"
            }]
        }
        results, requested = audit.validate_scan(good, task, self.root)
        self.assertEqual(len(results), 1)
        self.assertEqual(requested, [])
        bad = json.loads(json.dumps(good))
        bad["findings"][0]["line"] = 999
        with self.assertRaisesRegex(ValueError, "out of range"):
            audit.validate_scan(bad, task, self.root)
        bad["findings"][0]["line"] = 2
        bad["findings"][0]["check_id"] = "SEC-999"
        with self.assertRaisesRegex(ValueError, "check ID"):
            audit.validate_scan(bad, task, self.root)

    def test_mocked_run_resume_and_context_request(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        tasks = audit.read_json(run / "tasks.json")
        task = next(t for t in tasks if t["category"] == 1)
        audit.json_write(run / "tasks.json", [task])
        replies = iter([
            {"status": "needs_context", "requested_files": ["Services/OrderRepository.cs"], "findings": []},
            {"status": "completed", "requested_files": [], "findings": []},
        ])
        with patch.object(audit, "codex", side_effect=lambda *a: next(replies)) as fake:
            audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
            self.assertEqual(fake.call_count, 2)
        completed = audit.read_json(run / "tasks.json")[0]
        self.assertEqual(completed["state"], "completed")
        self.assertEqual(completed["continuations"], 1)
        self.assertEqual(completed["attempts"], 2)
        audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
        self.assertEqual(audit.read_json(run / "tasks.json")[0]["state"], "completed")

    def test_failed_worker_retries_then_is_reported(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        tasks = audit.read_json(run / "tasks.json")
        audit.json_write(run / "tasks.json", [tasks[0]])
        with patch.object(audit, "codex", side_effect=RuntimeError("secret connection data")) as fake:
            audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
            self.assertEqual(fake.call_count, 2)
        one = audit.read_json(run / "tasks.json")[0]
        self.assertEqual(one["state"], "failed")
        self.assertEqual(one["attempts"], 2)
        self.assertNotIn("secret connection data", (run / "tasks.json").read_text())

    def test_save_finding_deduplicates(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        task = {"id": "task-1"}
        value = {"check_id": "SEC-004", "title": "Potential IDOR",
                 "severity": "high", "file": "Controllers/OrdersController.cs",
                 "line": 2, "evidence": "Unchecked ID", "impact": "Unauthorized access",
                 "remediation": "Authorize"}
        audit.save_findings(run, task, [dict(value), dict(value)])
        self.assertEqual(len(list((run / "findings").glob("*.json"))), 1)


if __name__ == "__main__":
    unittest.main()
