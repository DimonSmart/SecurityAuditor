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

    def tasks(self, run):
        return list(audit.iter_tasks(run))

    def replace_tasks(self, run, tasks):
        conn = audit.task_store(run)
        try:
            with conn:
                conn.execute("DELETE FROM tasks")
                conn.executemany(
                    "INSERT INTO tasks(seq, state, payload) VALUES (?, ?, ?)",
                    ((n, task["state"], json.dumps(task)) for n, task in enumerate(tasks, 1))
                )
        finally:
            conn.close()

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
        tasks = self.tasks(run)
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
        tasks = self.tasks(run)
        task = next(t for t in tasks if t["category"] == 1)
        self.replace_tasks(run, [task])
        replies = iter([
            {"status": "needs_context", "requested_files": ["Services/OrderRepository.cs"], "findings": []},
            {"status": "completed", "requested_files": [], "findings": []},
        ])
        with patch.object(audit, "codex", side_effect=lambda *a: next(replies)) as fake:
            audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
            self.assertEqual(fake.call_count, 2)
        completed = self.tasks(run)[0]
        self.assertEqual(completed["state"], "completed")
        self.assertEqual(completed["continuations"], 1)
        self.assertEqual(completed["attempts"], 2)
        audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
        self.assertEqual(self.tasks(run)[0]["state"], "completed")

    def test_failed_worker_stops_immediately_and_preserves_diagnostic(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        tasks = self.tasks(run)
        self.replace_tasks(run, [tasks[0], tasks[1]])
        with patch.object(audit, "codex", side_effect=RuntimeError(
                "Codex exited with status 1.\nerror: unsupported --output-schema")) as fake:
            with self.assertRaisesRegex(audit.AuditFailed, "unsupported --output-schema"):
                audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
            self.assertEqual(fake.call_count, 1)
        first, second = self.tasks(run)
        self.assertEqual(first["state"], "failed")
        self.assertEqual(first["attempts"], 1)
        self.assertEqual(second["state"], "pending")
        diagnostic = audit.read_json(run / "last-error.json")
        self.assertEqual(diagnostic["task_index"], 1)
        self.assertEqual(diagnostic["error_type"], "RuntimeError")
        self.assertIn("unsupported --output-schema", diagnostic["message"])
        self.assertIn("Last worker error", (run / "report.md").read_text())

        with patch.object(audit, "codex", return_value={
                "status": "completed", "findings": [], "requested_files": []}) as fake:
            audit.run_scan(run, self.root, minutes=1, model="mock", provider="cloud", task_seconds=5)
            self.assertEqual(fake.call_count, 2)
        self.assertTrue(all(task["state"] == "completed" for task in self.tasks(run)))
        self.assertFalse((run / "last-error.json").exists())

    def test_codex_process_failure_includes_redacted_stderr(self):
        from types import SimpleNamespace
        with patch.object(audit.subprocess, "run", return_value=SimpleNamespace(
                returncode=2,
                stderr="error: unrecognized option --output-schema\n"
                       "Authorization: Bearer abc-secret-token-123\n"
                       "api_key: secret_value")):
            with self.assertRaises(RuntimeError) as caught:
                audit.codex(self.root, "scan", audit.SCHEMA, "mock", "ollama", 10)
        error = str(caught.exception)
        self.assertIn("unrecognized option", error)
        self.assertIn("exited with status 2", error)
        self.assertNotIn("abc-secret-token-123", error)
        self.assertNotIn("secret_value", error)

    def test_diagnostic_keeps_terminal_error_after_long_model_pull(self):
        raw = "Codex started\n" + "\n".join(
            f"pulling layer {n}: 100%" for n in range(100)) + "\nError: model download failed: disk full"
        result = audit.safe_diagnostic(raw)
        self.assertIn("model download failed: disk full", result)
        self.assertIn("Codex started", result)
        self.assertIn("omitted", result)
        self.assertNotIn("pulling layer 50", result)

    def test_ollama_worker_forces_consistent_codex_provider(self):
        from types import SimpleNamespace
        with patch.object(audit.subprocess, "run", return_value=SimpleNamespace(
                returncode=1, stderr="expected test error")) as mocked:
            with self.assertRaises(RuntimeError):
                audit.codex(self.root, "audit", audit.SCHEMA, "gpt-oss", "ollama", 5)
        args = mocked.call_args.args[0]
        self.assertIn("--oss", args)
        self.assertEqual(args[args.index("--local-provider") + 1], "ollama")
        self.assertEqual(args[args.index("-c") + 1], 'model_provider="ollama"')

    def test_cloud_worker_does_not_force_local_provider(self):
        from types import SimpleNamespace
        with patch.object(audit.subprocess, "run", return_value=SimpleNamespace(
                returncode=1, stderr="expected test error")) as mocked:
            with self.assertRaises(RuntimeError):
                audit.codex(self.root, "audit", audit.SCHEMA, "gpt-6", "cloud", 5)
        args = mocked.call_args.args[0]
        self.assertNotIn("--oss", args)
        self.assertNotIn("--local-provider", args)
        self.assertNotIn("-c", args)

    def test_timeout_failure_message(self):
        import subprocess
        exc = subprocess.TimeoutExpired(cmd=["codex", "exec"], timeout=30)
        self.assertIn("30 seconds", audit.failure_reason(exc))

    def test_sqlite_plan_replaces_monolithic_json(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        self.assertTrue((run / "tasks.sqlite3").exists())
        self.assertFalse((run / "tasks.json").exists())
        self.assertGreater(audit.task_count(run), 0)

    def test_legacy_migration_preserves_partial_progress(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        legacy = self.tasks(run)
        legacy[0]["state"] = "completed"
        legacy[0]["attempts"] = 1
        (run / "tasks.sqlite3").unlink()
        audit.json_write(run / "tasks.json", legacy)
        migrated = self.tasks(run)
        self.assertEqual(migrated[0]["state"], "completed")
        self.assertEqual(migrated[0]["attempts"], 1)
        self.assertTrue((run / "tasks.legacy.json").is_file())
        self.assertFalse((run / "tasks.json").exists())
        self.assertEqual(self.tasks(run), migrated)

    def test_migration_keeps_inconsistent_legacy_untouched(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        (run / "tasks.sqlite3").unlink()
        audit.json_write(run / "tasks.json", self.tasks_from_original_manifest(run))
        with self.assertRaisesRegex(ValueError, "disagrees with manifest"):
            self.tasks(run)
        self.assertTrue((run / "tasks.json").is_file())

    def tasks_from_original_manifest(self, run):
        return [{"id": "missing", "state": "pending"}]

    def test_single_task_checkpoint_does_not_modify_other_rows(self):
        run = audit.make_plan(self.root, self.root / ".security-audit" / "runs")
        original = self.tasks(run)
        self.assertGreater(len(original), 1)
        conn = audit.task_store(run)
        try:
            task = dict(original[0])
            task["state"] = "running"
            task["attempts"] = 1
            audit.update_task(conn, 1, task)
        finally:
            conn.close()
        current = self.tasks(run)
        self.assertEqual(current[0]["state"], "running")
        self.assertEqual(current[1:], original[1:])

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
