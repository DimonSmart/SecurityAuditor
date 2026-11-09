import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from repo_outline import make_outline, MAX_AREAS, MAX_PROJECTS


class OutlineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def test_outline_contains_scopes_not_file_dump(self):
        for n in range(90):
            path = self.root / "src" / "App.Api" / f"Class{n}.cs"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("class C {}")
        (self.root / "src" / "App.Api" / "App.Api.csproj").write_text("<Project />")
        (self.root / "src" / "App.Api" / "a-secret-name.md").write_text("private")
        outline = make_outline(self.root)
        self.assertEqual(outline["source_files"], 90)
        self.assertEqual(outline["projects_total"], 1)
        self.assertIn("src/App.Api/App.Api.csproj", outline["projects"])
        self.assertEqual(outline["areas"][0]["path"], "src/App.Api")
        self.assertEqual(outline["areas"][0]["source_and_project_files"], 91)
        self.assertNotIn("Class89.cs", json.dumps(outline))
        self.assertNotIn("a-secret-name.md", json.dumps(outline))

    def test_outline_caps_project_and_area_lists(self):
        for n in range(40):
            path = self.root / "src" / f"Proj{n:02d}" / f"Proj{n:02d}.csproj"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("<Project />")
        result = make_outline(self.root)
        self.assertEqual(result["projects_total"], 40)
        self.assertEqual(len(result["projects"]), MAX_PROJECTS)
        self.assertEqual(result["projects_omitted"], 40 - MAX_PROJECTS)
        self.assertEqual(result["areas_total"], 40)
        self.assertEqual(len(result["areas"]), MAX_AREAS)
        self.assertEqual(result["areas_omitted"], 40 - MAX_AREAS)


if __name__ == "__main__":
    unittest.main()
