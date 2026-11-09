# SecurityAuditor

Resumable code-security review for large repositories, using narrow LLM workers and an external deterministic orchestrator. Codex can run against local Ollama models. The **74 original checks** (SEC-001–SEC-074) are preserved verbatim in [the checklist](rules/security-code-audit-checklist.md); [ten specialists](agents/) are divided by its ten sections.

## Design

`Codex Skill → Python coordinator → bounded tasks (1–2 checks × nearby source snippets) → persistent findings → independent verifier → top findings + coverage report`.

The deterministic coordinator handles repository inventory, task planning, time limits, persistence, retries and reporting. Each Codex invocation begins with a fresh context. No recursive model-controlled folder traversal. Evidence is scoped to actual files and line numbers. No check silently becomes **passed** when there are no findings; incomplete scope remains visible.

## Requirements

- Python 3.10+ (standard library, no pip dependencies).
- Codex CLI on `PATH` for LLM execution; `codex exec --help` should show `--output-schema` and `--output-last-message`.
- Ollama running with a model capable of following instructions and returning JSON, e.g. `ollama pull gpt-oss:20b`. Use another `--model` as appropriate. Ollama/Codex compatibility is version-dependent.
- A Git repository to scan is recommended (non-Git directories also work).

## Usage

From this cloned plugin repository:

```bash
python scripts/security_audit.py plan --repo /path/to/target
python scripts/security_audit.py scan --repo /path/to/target --minutes 60 --model gpt-oss:20b
```

The first command only creates a plan; the second creates and executes a new plan. To **execute the previously planned run**, pass its path to `--run`:

```bash
python scripts/security_audit.py scan --repo /path/to/target --run /path/to/target/.security-audit/runs/<run-id> --minutes 60
python scripts/security_audit.py verify --repo /path/to/target --run /path/to/target/.security-audit/runs/<run-id> --minutes 20
python scripts/security_audit.py report --repo /path/to/target --run /path/to/target/.security-audit/runs/<run-id>
```

Use `--provider cloud --model <model-name>` to run via regular Codex instead of Ollama. Budget applies to the current invocation; re-running with `--run` continues unfinished tasks, not an expired clock. The CLI prints each dispatched job and its status. Pressing Ctrl+C leaves completed task states intact; run `scan --run ...` to resume. The Markdown summary is regenerated periodically and on interruption rather than after every task. Use `--max-chars 12000` and `--task-seconds 180` to tune the worker context and per-job timeout.

Run output defaults to `<target>/.security-audit/runs/<UTC-id>/` and includes `manifest.json`, `tasks.sqlite3`, `findings/*.json`, `coverage.json`, `report.md`. Task status is stored transactionally in SQLite, one row per job. When resuming runs created by older versions, `tasks.json` is automatically imported and preserved as `tasks.legacy.json`. Add `.security-audit/` to the target repository's `.gitignore` before scanning. The tool itself does not edit the target Git ignore file.

## Install as Codex plugin / skill

The Codex package manifest is [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) and exposes the `security-audit` Skill. Install the cloned directory as a local plugin using your supported Codex client, or use the Skill manually from this checkout. The Python orchestrator and all ten specialist instructions must remain alongside the Skill; copying `SKILL.md` by itself is insufficient. The CLI also runs independently of plugin installation.

## Safety and accuracy

This is a **source-review assistant, not a proof of secure software**. Routing is conservative but heuristic; no candidate tasks means **not_assessed**, not N/A. A completed task only covers the assigned snippet and check. Findings begin `needs_verification`. The verifier may confirm, reject or retain uncertainty. A snapshot hash blocks resume when checked files change. Files above 512 KiB, non-source formats, symlinks, ignored and generated files are not scanned; inventory coverage is not equivalent to whole-program analysis. Cross-file cases can request additional files (maximum two follow-ups, bounded size). For deeper whole-application analysis, enrich the inventory with symbol and call graph resolution.

The scanner never executes source code and invokes workers with a read-only sandbox. Codex may still read project agent instructions; run it only in repositories you trust to be opened in Codex. Treat all generated findings as sensitive and store outputs securely. Avoid sending literal secrets and use an isolated environment when scanning unknown repositories. Do not run a scanned repository's scripts or tests as part of this workflow.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- Roslyn-powered cross-file call-chain inventory and better endpoint grouping.
- More precise applicability rules, explicit N/A rationales, and measured coverage of excluded files.
- Gold-set evals for local models; track recall, precision and budget per check.
- Parallel workers with independent resource limits and schema-failure recovery.

## macOS example

From `/Users/Dmitrii_Dorogoi/source/repos/SecurityAuditor`:

```bash
python3 scripts/security_audit.py scan --repo /Users/Dmitrii_Dorogoi/source/repos/CSharpGit/ --minutes 60 --model gpt-oss:20b
```

If a prior audit was interrupted, pass `--run /Users/Dmitrii_Dorogoi/source/repos/CSharpGit/.security-audit/runs/<existing-run-id>` to resume instead of starting over. Existing `tasks.json` queues will migrate on first use.

## Worker failures (fail-fast)

The scanner **stops on the first failed worker call**, prints a sanitized Codex/Ollama diagnostic, saves `last-error.json` alongside `report.md`, and exits with status 1. It does not retry failed tasks automatically within a run. Use `scan --run <existing-run-id>` after fixing the cause: the failed task is retried once in that invocation, and previous completed tasks remain completed. Missing or malformed JSON, schema mismatches, Codex nonzero exits and timeouts all stop the scan. A valid `needs_context` response is not a failure and can continue with bounded context. Do not paste full unredacted terminal logs if they may contain secrets.

Codex startup output can be long (for example while pulling a multi-GB Ollama model). Error diagnostics retain both initial CLI context and the **last 10 lines**, where the final failure reason is usually printed.
