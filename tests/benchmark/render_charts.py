#!/usr/bin/env python3
"""Render deterministic SVG charts from completed benchmark JSONL records."""
from __future__ import annotations

import json
import math
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "tests/benchmark/results"
IMAGES = ROOT / "docs/images"


def load_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def eligible_full_pipeline(row: dict) -> bool:
    pipeline = row.get("pipeline_completed")
    if pipeline is None:
        metrics = row.get("benchmark_metrics") or {}
        pipeline = (row.get("llm_process_exit_code") == 0
                    and "Status: BLOCKED" not in str(row.get("final_report", ""))
                    and bool(metrics.get("agent_launches_total"))
                    and isinstance(row.get("benchmark_findings"), list))
    if not pipeline:
        return False
    stored = row.get("discovery_scope_coverage_complete")
    if isinstance(stored, bool):
        return stored
    metrics = row.get("benchmark_metrics") or {}
    full, partial, unreviewed = (metrics.get("discovery_full_files"),
                                 metrics.get("discovery_partial_files"),
                                 metrics.get("discovery_unreviewed_files"))
    corpus_count = row.get("corpus_file_count")
    if not all(isinstance(value, int) for value in (full, partial, unreviewed, corpus_count)):
        return False
    if partial != 0 or unreviewed != 0:
        return False
    if row.get("architecture") == "v2-triage":
        y, n, bypassed = (metrics.get("triage_y"), metrics.get("triage_n"), metrics.get("triage_bypassed_files"))
        return (all(isinstance(value, int) for value in (y, n, bypassed))
                and y + n + bypassed == corpus_count and full == y + bypassed)
    return full == corpus_count


def chart(path: Path, title: str, ylabel: str, labels: list[str], values: list[float], color: str,
          number_format: str = ".1f") -> None:
    width, height = 900, 440
    left, right, top, bottom = 80, 28, 62, 92
    plot_width, plot_height = width - left - right, height - top - bottom
    maximum = max(values, default=0.0)
    ceiling = max(1.0, math.ceil(maximum / 5.0) * 5.0)
    gap = plot_width / max(1, len(labels))
    bar_width = min(72.0, gap * 0.62)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#fff"/>',
             f'<text x="{width/2}" y="34" text-anchor="middle" font-family="Arial,sans-serif" font-size="21" font-weight="700">{escape(title)}</text>']
    for step in range(6):
        value = ceiling * step / 5
        y = top + plot_height * (1 - step / 5)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#d7dee8"/>')
        parts.append(f'<text x="{left-12}" y="{y+4:.1f}" text-anchor="end" font-family="Arial,sans-serif" font-size="12" fill="#475569">{format(value, number_format)}</text>')
    parts.append(f'<text x="20" y="{top+plot_height/2}" transform="rotate(-90 20 {top+plot_height/2})" text-anchor="middle" font-family="Arial,sans-serif" font-size="14">{escape(ylabel)}</text>')
    for i, (label, value) in enumerate(zip(labels, values)):
        x = left + gap * (i + 0.5) - bar_width / 2
        bar_height = plot_height * value / ceiling
        y = top + plot_height - bar_height
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" height="{bar_height:.1f}" rx="4" fill="{color}"/>')
        parts.append(f'<text x="{x+bar_width/2:.1f}" y="{y-8:.1f}" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#1e293b">{format(value, number_format)}</text>')
        parts.append(f'<text x="{x+bar_width/2:.1f}" y="{top+plot_height+24}" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700">{escape(label)}</text>')
    parts.append(f'<text x="{width/2}" y="{height-20}" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#64748b">Mean across completed, eligible runs only</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    triage = load_jsonl(RESULTS / "experiment-a-small-final-v2-A1-A7.jsonl")
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in triage:
        if row.get("experiment") == "A" and row.get("total_seconds") is not None:
            groups[row["variant"]].append(row)
    if groups:
        labels = sorted(groups, key=lambda x: int(x[1:]))
        chart(IMAGES / "declarative-v2-triage-time.svg", "Experiment A · Small corpus · Triage wall time",
              "Seconds per 30-file run", labels,
              [sum(row["total_seconds"] for row in groups[x]) / len(groups[x]) for x in labels], "#2563eb")
        chart(IMAGES / "declarative-v2-triage-calls.svg", "Experiment A · Small corpus · LLM requests",
              "Requests per run", labels,
              [sum(row["llm_requests"] for row in groups[x]) / len(groups[x]) for x in labels], "#0f766e")

    audits = load_jsonl(RESULTS / "experiment-b-medium.jsonl")
    audits += load_jsonl(RESULTS / "experiment-c-medium.jsonl")
    eligible = [r for r in audits if eligible_full_pipeline(r) and r.get("elapsed_seconds") is not None]
    b = [r for r in eligible if r.get("experiment") == "B"]
    if b:
        by_arch = {r["architecture"]: r for r in b}
        labels = [x for x in ("v1", "v2-no-triage", "v2-triage") if x in by_arch]
        chart(IMAGES / "declarative-v2-medium-audit-time.svg", "Experiment B · Medium corpus · Full audit time",
              "Seconds", labels, [by_arch[x]["elapsed_seconds"] for x in labels], "#7c3aed")
    c = [r for r in eligible if r.get("experiment") == "C" and r.get("architecture") == "v2-triage"]
    if not any(r.get("parallelism") == 1 for r in c):
        # Experiment B's completed V2-Triage p1 run is also the C1 observation.
        c1 = next((r for r in b if r.get("architecture") == "v2-triage" and r.get("parallelism") == 1), None)
        if c1 is not None:
            c.append(c1)
    if c:
        c.sort(key=lambda r: r["parallelism"])
        chart(IMAGES / "declarative-v2-concurrency-time.svg", "Experiment C · Medium corpus · V2 concurrency",
              "Seconds", [str(r["parallelism"]) for r in c], [r["elapsed_seconds"] for r in c], "#c2410c")


if __name__ == "__main__":
    main()
