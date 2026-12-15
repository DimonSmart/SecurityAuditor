#!/usr/bin/env python3
"""Prepare inert, deterministic SecurityAuditor benchmark targets."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "tests/fixtures/declarative-v2/seed"
REAL = {
    "Build-Plugins.ps1": ROOT / "scripts/Build-Plugins.ps1",
    "build_plugins.py": ROOT / "scripts/build_plugins.py",
}
SIZES = {"small": 30, "medium": 250, "large": 1200}
BOUNDARIES = (16383, 16384, 16385)
CORPUS_ELIGIBLE_SUFFIXES = {".cs", ".py", ".ps1", ".json"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_boundary(path: Path, size: int) -> None:
    prefix = f"// inert UTF-8 byte-boundary specimen: {size}\n".encode("ascii")
    if len(prefix) >= size:
        raise ValueError(f"Boundary prefix is too large for {size}")
    path.write_bytes(prefix + b" " * (size - len(prefix) - 1) + b"\n")
    if path.stat().st_size != size:
        raise AssertionError(f"Failed to create {size}-byte boundary file")


def make_tree(root: Path, size_name: str) -> dict:
    target = root / size_name
    target.mkdir(parents=True, exist_ok=False)
    for path in sorted(SEED.iterdir()):
        if path.is_file():
            shutil.copyfile(path, target / path.name)
    for name, source in REAL.items():
        shutil.copyfile(source, target / f"real_{name}")
    for size in BOUNDARIES:
        write_boundary(target / f"Boundary{size}.cs", size)
    base_count = len([p for p in target.iterdir() if p.is_file()])
    for i in range(1, SIZES[size_name] - base_count + 1):
        (target / f"Filler{i:04d}.cs").write_text(
            f"public sealed record Filler{i:04d}(int Id, string Label);\n",
            encoding="utf-8",
            newline="\n",
        )
    paths = sorted(p for p in target.rglob("*") if p.is_file())
    if len(paths) != SIZES[size_name]:
        raise AssertionError(f"{size_name}: expected {SIZES[size_name]}, got {len(paths)}")
    ineligible = [p.relative_to(target).as_posix() for p in paths
                  if p.suffix.lower() not in CORPUS_ELIGIBLE_SUFFIXES]
    if ineligible:
        raise AssertionError(f"Benchmark corpus files must be policy-eligible source/config files: {ineligible}")
    return {
        "name": size_name,
        "file_count": len(paths),
        "expected_eligible_file_count": len(paths),
        "total_bytes": sum(p.stat().st_size for p in paths),
        "files": [
            {"path": p.relative_to(target).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)}
            for p in paths
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path, help="new, empty directory outside this repository")
    args = parser.parse_args()
    out = args.out.expanduser().resolve()
    if out == ROOT or ROOT in out.parents:
        raise SystemExit("Corpus output must be outside the repository")
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"Refusing non-empty output: {out}")
    out.mkdir(parents=True, exist_ok=True)
    manifest = {
        "generator": "tests/benchmark/prepare_corpus.py",
        "repository_commit": __import__("subprocess").check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
        ).strip(),
        "synthetic_seed": "tests/fixtures/declarative-v2/seed",
        "real_sources": {name: str(path.relative_to(ROOT)) for name, path in REAL.items()},
        "boundary_sizes_bytes": list(BOUNDARIES),
        "corpora": [make_tree(out, name) for name in SIZES],
    }
    (out / "corpus-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"out": str(out), "corpora": {c["name"]: c["file_count"] for c in manifest["corpora"]}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
