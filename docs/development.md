# Development and distribution

[Back to README](../README.md) · [Installation](installation.md) · [Architecture](architecture.md)

## Repository layout

- `src/`: canonical Skills, role references, SEC rules and line protocols.
- `platforms/`: native host adapters and marketplace templates.
- `scripts/`: development-only packaging and installer helpers.
- `tests/manual/`: native host acceptance scenarios.
- `tests/compatibility/file_selection.py`: development-only checks of installed mechanical eligibility and ordering commands on inert fixtures.
- `.idd/`: product intent and engineering guardrails.
- `docs/`: human-facing explanations and SVG illustrations; not runtime instructions.

Keep the canonical sources authoritative. Do not edit generated packages. The plugin does not ship an executable audit runtime. Read [AGENTS.md](../AGENTS.md) before changing the project.

## Build

Python 3.10+ (standard library only); PowerShell 7+ is optional.

```powershell
pwsh ./scripts/Build-Plugins.ps1
pwsh ./scripts/Build-Plugins.ps1 -Platform Claude
pwsh ./scripts/Build-Plugins.ps1 -Platform Codex
```

Alternatively run `python scripts/build_plugins.py`. Packages are under `dist/<platform>/plugins/security-auditor/`; deterministic ZIPs are in `dist/`. See [installation](installation.md) for native host configuration.

## CI and distribution

Ordinary branch pushes do not trigger packaging CI. Relevant pull requests trigger Plugin compatibility on Linux, Windows and macOS. Use **Actions → Build plugins → Run workflow** to build and validate both packages on one Linux runner and download the `plugin-packages` artifact; this never publishes a release. Use **Actions → Plugin compatibility → Run workflow** only when cross-platform PowerShell build and installer dry-run checks are needed (Linux, Windows, macOS). These workflows become manually dispatchable after they exist on the default branch. No authenticated native CLI acceptance is implied by these checks.

To publish the next version from a clean checkout, run `publish-next-version.bat` on Windows, or `pwsh ./publish-next-version.ps1` on any platform. The script fetches tags, updates main with a fast-forward only pull, chooses the greater of the configured version and latest stable tag plus one patch, updates version.json if needed, and atomically pushes the version commit and annotated tag. Use `-DryRun` to preview (fetches metadata only); a first release uses the configured 0.14.0 if no higher tag exists. For a planned minor/major bump, commit the desired higher version.json first.

A pushed `vMAJOR.MINOR.PATCH` tag starts **Release plugins**; no manual GitHub release creation is needed. The job validates the tag against version.json, builds both packages, verifies reproducibility, atomically pushes both marketplace branches, then creates the GitHub Release and uploads both archives. If publication fails, rerun the failed job or manually dispatch Release plugins against that same tag (not main). Do not delete or reuse published version tags. The release workflow publishes ZIP assets and marketplace-only branches `release/codex` and `release/claude`. Register the corresponding branch as a marketplace source: Codex `DimonSmart/SecurityAuditor@release/codex`, Claude `DimonSmart/SecurityAuditor#release/claude` (or use a local checkout of the branch if your host does not accept ref syntax). Branches and assets appear only after a successful release workflow. Official marketplace submission is separate from self-hosted distribution.

Native smoke and full E2E tests must still be executed on each host; static package validation is not evidence of successful delegation. See [cross-host acceptance](../tests/manual/platform-packages.md).

## Declarative V2 acceptance

The package builder validates both hosts, including the complete canonical threat-map title sequence. Static checks do not prove native parallel execution or LLM quality. Run [the comparison protocol](../tests/manual/declarative-v2.md) and record actual results in [evaluation](declarative-v2-evaluation.md) before considering a default-mode change.

## Native acceptance and failure handling

A plugin listed by the CLI only establishes *discovery*, not functioning delegation. The host must offer a native generic spawn/wait interface with fresh child context; otherwise `$security-audit` reports `BLOCKED` and must not mimic the workflow in one thread. Codex Desktop may differ from CLI. Validate actual spawn-returned handles (`task_name` or ID), completed child results, installed ROLE_SKILL assignments, subsequent Finder/Investigator/Verifier and no target writes. Do not regard a narrative claiming that agents ran as a smoke pass. Hidden child tool-call/output transcripts are not a parent acceptance prerequisite. External testers inspect them if available and record their absence as a limit on independent observation, without turning a valid run into BLOCKED.

Manual acceptance scenarios in `tests/manual/` use real native Codex agents and an external authorized sample project. There is no executable audit engine or simulated-LLM test runner. The optional PowerShell script is a separate developer-only installer, never used as an audit runtime.

### Smoke prompt (from an unrelated project)

```text
$security-audit
MODE=smoke
Проверь текущий проект.
Запусти один Finder через обычный нативный subagent.
Не изменяй проект.
```

### Full E2E prompt (from an unrelated project)

```text
$security-audit
Проверь текущий проект на Path Traversal.
Найди до одной подтверждённой уязвимости.
MODE=full
```

Confirm Inventory Coordinator → Inventory → optional Map → Scheduler → File Scanner → Finder → Investigator → independent Verifier through actual returned handles/results and validated contracts, budget and limitations, immutable target, and separate installed skill paths. Record optional trace visibility separately. Static tests and Codex plugin listing cannot replace native execution.

Additional manual scenarios: [Scheduler](../tests/manual/scheduler.md), [file-plan demo](../tests/manual/file-plan-demo.md), [File Scanner](../tests/manual/file-scanner.md), [Surface Inventory](../tests/manual/surface-inventory.md), [Inventory Coordinator](../tests/manual/inventory-coordinator.md), [priority queue](../tests/manual/file-priority.md), [autonomous continuation](../tests/manual/autonomous-continuation.md), [protocol regression](../tests/manual/protocol-0.13.2.md).

## Documentation maintenance

Update the matching SVG and explanation when a canonical workflow changes. Keep labels in English, use standalone vector SVGs with an explicit background and accessible title/description, and distinguish native delegation from data handoffs. The examples are illustrative, not benchmark results. Do not introduce architecture or storage that does not exist in the canonical Skills.
