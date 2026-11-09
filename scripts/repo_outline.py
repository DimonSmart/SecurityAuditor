#!/usr/bin/env python3
"""Bounded, deterministic project outline (filenames only, never source contents).

An outline helps a slow model choose a search scope without dumping every file
path into its context. It is NOT a vulnerability scanner or coverage report.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import subprocess

SOURCE_EXT = {".cs", ".fs", ".vb", ".razor", ".cshtml", ".js", ".ts", ".tsx",
              ".jsx", ".py", ".go", ".rs", ".sql", ".php", ".sh", ".ps1"}
PROJECT_EXT = {".csproj", ".fsproj", ".vbproj", ".sln", ".slnx"}
MAX_PROJECTS = 24
MAX_AREAS = 20


def make_outline(repo: Path) -> dict:
    repo = Path(repo).resolve()
    # git ls-files excludes ignored build artifacts; only names enter this tool.
    # This is allowed in the read-only target repo and involves no source execution.
    result = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        capture_output=True, timeout=30, check=False,
    )
    if result.returncode != 0:
        raise ValueError("Cannot enumerate tracked and unignored files; a Git repository is required")
    names = sorted({p.decode("utf-8", errors="replace").replace("\\", "/")
                    for p in result.stdout.split(b"\0") if p})
    projects = sorted(n for n in names if Path(n).suffix.lower() in PROJECT_EXT)
    source_count = sum(Path(n).suffix.lower() in SOURCE_EXT for n in names)
    areas = Counter()
    for n in names:
        path = Path(n)
        if path.suffix.lower() not in SOURCE_EXT | PROJECT_EXT:
            continue
        parts = path.parts
        if len(parts) >= 2 and parts[0] in ("src", "tests", "test", "apps", "tools"):
            area = "/".join(parts[:2])
        else:
            area = parts[0] if len(parts) > 1 else "(root)"
        areas[area] += 1
    sorted_areas = sorted(areas.items(), key=lambda item: (-item[1], item[0]))
    return {
        "kind": "filename_only_navigation_not_security_assessment",
        "total_files": len(names),
        "source_files": source_count,
        "projects_total": len(projects),
        "projects": projects[:MAX_PROJECTS],
        "projects_omitted": max(0, len(projects) - MAX_PROJECTS),
        "areas_total": len(areas),
        "areas": [{"path": path, "source_and_project_files": count}
                  for path, count in sorted_areas[:MAX_AREAS]],
        "areas_omitted": max(0, len(areas) - MAX_AREAS),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(make_outline(args.repo), indent=2))
