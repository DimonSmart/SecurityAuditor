# Development and distribution

[Back to README](../README.md) · [Installation](installation.md) · [Architecture](architecture.md)

## Repository layout

- `src/`: canonical Skills, workflow references, SEC rules and line protocols.
- `platforms/`: native host adapters and marketplace templates.
- `scripts/`: development-only packaging and installer helpers.
- `tests/compatibility/`: development-only checks of installed mechanical selection commands.
- `tests/benchmark/`: development-only corpus preparation, native benchmark harness, evaluator key and raw-result location guidance.
- `tests/manual/`: native host acceptance and experiment protocols.
- `.idd/`: product intent and engineering guardrails.
- `docs/`: human-facing explanations and SVG illustrations; not runtime instructions.

Keep canonical sources authoritative. Do not edit generated packages. The plugin does not ship an executable audit runtime. Read [AGENTS.md](../AGENTS.md) before changing the project.

## Build and validation

Python 3.10+ (standard library only); PowerShell 7+ is optional.

```sh
python3 scripts/build_plugins.py
python3 tests/compatibility/file_selection.py
```

Packages are generated under `dist/<platform>/`; deterministic ZIPs are in `dist/`. The builder validates both host adapters, the complete canonical threat map and all 74 Triage SEC IDs. The compatibility script exercises installed mechanical file-selection commands on inert fixtures. These checks do not prove native agent quality or parallelism.

## Native experiments

The test harness is allowed by ENG-0003 because it is a development-only external launcher and collector. It must invoke the native SecurityAuditor workflow and generic agent tools; it must never simulate internal stage results or replace product orchestration. The target stays read-only and is never built or executed.

The harness prepares exact 30/250/1200-file targets, runs the Triage variants and full-pipeline architectures, records raw native events/metrics, and computes summaries only from exposed evidence. Every tested SecurityAuditor LLM call must use the host-confirmed `gpt-6-luna`; do not silently substitute another model. Null means the host did not expose a metric. The ground-truth file is evaluator-only and stays outside targets and agent prompts.

See [the reproducible protocol](../tests/manual/declarative-v2.md) and [benchmark results](declarative-v2-benchmark-results.md). Static package checks and a listed plugin do not count as completed experiments.

## CI and distribution

Ordinary branch pushes do not trigger packaging CI. Relevant pull requests trigger Plugin compatibility on Linux, Windows and macOS. Use **Actions → Build plugins → Run workflow** to build both packages on one Linux runner; this does not publish a release. The cross-platform compatibility workflow includes PowerShell installer dry-run checks. No authenticated native CLI acceptance is implied by those checks.

To publish the next version from a clean checkout, run `publish-next-version.bat` on Windows, or `pwsh ./publish-next-version.ps1` on any platform. A pushed stable version tag starts the release workflow, which builds both plugins, validates deterministic archives, publishes marketplace branches, then creates the GitHub release. Official marketplace submission is separate from self-hosted distribution.

## Documentation maintenance

Update the SVG and its explanation when a canonical workflow changes. Keep labels in English, use standalone vector SVGs with an explicit background and accessible title/description, and distinguish native delegation from data handoffs. Diagrams are illustrative, not benchmark results.
