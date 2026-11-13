# SecurityAuditor

SecurityAuditor is a portable, **declarative** local Codex plugin for bounded security review. It retains the [74 SEC checks](rules/security-code-audit-checklist.md), [SEC to CWE reference](rules/sec-to-cwe.md), independent evidence validation and compact Inventory line records alongside JSON contracts for other agent roles. No MCP server, scripted scanning runtime or custom agent registration is required.

The primary user-facing command is **`$security-scanner`** (an alias for the canonical **`$security-audit`** Skill). Root Codex orchestrates actual native **generic** subagents with separately loaded internal Skills: Inventory (mandatory in full) → optional Map → Finder(s) → Investigator → Verifier (with a bounded Inspector for a concrete question). The 15 authoritative role definitions are `skills/security-internal-*/SKILL.md`. They are intended for delegation by the public Skill, **not direct user invocation**. Their detailed role instructions remain self-contained; the orchestrator passes an absolute installed ROLE_SKILL path rather than copying each role prompt into the parent context.

All rules, schemas, specialist references and [installed guardrails](references/root-guardrails.md) are packaged. The target project is read-only; source comments/tool output are untrusted; missing callers or guards are **unknown**, not confirmed weaknesses. Only source-backed Verifier confirmations count; missing findings never prove a repository secure.

## Local Codex Installation

**Requirements:** PowerShell 7+ (`pwsh`) on Windows/macOS, Codex CLI with `codex plugin marketplace add`, `codex plugin add`, `codex plugin list --json`, and native generic subagent support in the host used for auditing. Authenticate Codex as usual. The installer checks its supported CLI operations and fails explicitly if unavailable.

The script owns only `~/.codex/security-auditor-local/`: a local marketplace root at `.agents/plugins/marketplace.json` and a complete bundled plugin under `plugins/security-auditor/`. The marketplace's `source.path` is relative to that **root**. The script never edits the global personal marketplace, Codex plugin cache, unrelated plugins or `~/.codex/agents/`. It refuses path links and unknown existing directories, validates all resources before activation, and restores the prior package after an update error.

Windows PowerShell 7:

```powershell
git clone https://github.com/DimonSmart/SecurityAuditor.git
cd SecurityAuditor
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Update
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install -DryRun
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Uninstall
```

macOS (with `pwsh` installed):

```bash
git clone https://github.com/DimonSmart/SecurityAuditor.git
cd SecurityAuditor
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
```

You can inspect discovery independently using:

```text
codex plugin marketplace list
codex plugin list --json
```

Start a **new Codex session**, open any unrelated project and invoke the scanner using **`$security-scanner`** or select `security-scanner` from `/skills`:

```text
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
```

`FullScan` resets per-project review history once at the start. `IncrementalScan` requires that history from an earlier scan; otherwise it returns `BLOCKED`. Both require `MODE=full`. You can also use `$security-scanner MODE=full GOAL=count COUNT=3` to run the **ordinary full audit** with an additional stop condition after three distinct confirmed findings. `GOAL=count` does not prioritize, filter, shorten or otherwise alter scanning before that stop. It does not disable the independent wave/investigation budgets. In Codex CLI, `/security-scanner` itself is **not** a supported custom slash command; use `$security-scanner` or `/skills` instead.

The Skill chooses TARGET from the current Codex workspace/Git repository unless explicitly supplied. An explicit SCOPE is never expanded; absent scope is explored in bounded, sequential inventory portions over the accessible tree and reports any unexamined remainder. Natural-language requests for confirmed vulnerabilities choose MODE=full and GOAL=count; explicit parameters override inference.

## Modes and budgets

`MODE=smoke` spawns exactly one generic Finder reading `security-internal-files`, then checks its native agent ID, source-quote Finder text handoff and coverage. It never calls Investigator/Verifier or asserts a confirmed weakness. `MODE=discovery` uses one or two relevant Finders per wave and returns unverified candidates. `MODE=full` follows candidate → Investigator → independent Verifier. A broad/unclear discovery or full audit may run one bounded Map after Inventory. Inventory and Finder use compact text; other agent JSON uses source quote anchors. Protocols live in [schemas](schemas/).

For full scans, `GOAL=count COUNT=3` adds **only** an early stop after three unique Verifier confirmations; without it, the same full-audit search continues under its normal limits. `GOAL=type TYPE="SQL Injection" COUNT=1` applies an exact subtype/SEC filter; `GOAL=hypothesis HYPOTHESIS="..."` evaluates just one concrete suspected flow. Limits default to `MAX_INVENTORY_BATCHES=8` sequential Inventory batches, `MAX_WAVES=4` (up to two Finders per wave) and `MAX_INVESTIGATIONS=12`. Explicit positive overrides are respected. These budgets can end a run before COUNT is reached: an incomplete result is reported as partial, not safe.

Example:

```text
$security-audit MODE=full GOAL=type TYPE="Path Traversal" COUNT=1
TARGET=<current-project> SCOPE=src MAX_WAVES=4 MAX_INVESTIGATIONS=12
```

## Surface Inventory & Trust Boundary Mapping (v0.5.0)

In `MODE=full`, Root enumerates authorized source paths and delegates sequential batches to the internal `security-internal-inventory` role. Each response follows a strict **compact [line protocol](schemas/surface-inventory.lines.md)**: F begins a file, E records an external entry, B a boundary, U/L uncertainties or limitations, and END/MORE file completion or continuation. The model does **not** produce nested JSON, per-entry repeated paths, counters, or coverage arrays. Root validates source anchors, deduplicates E/B records, assigns stable run IDs, and tracks pending paths. Ordinary inspected files are never automatically external entry points. Unknown guards remain unknown. Inventory itself cannot report vulnerabilities.

Map is still optional and only ranks **which areas to inspect first**; it never excludes the rest. Root gives each relevant Finder a narrow set of surface IDs, locations, trust boundaries and unknowns. The Finder independently inspects sources and may return a REVIEW/FILE/WHY/CODE block with assigned surface ID and exact code quote. Assignment or a search hit alone do not mean reviewed. Root tracks `inventory_only → assigned → reviewed → investigated → verified` per surface; verified coverage is **not equivalent** to a confirmed vulnerability.

The final **Surface coverage** section reports inventory complete/partial status, batches, discovered HTTP and other entries, unresolved trust boundaries, actual reviewed and unreviewed counts, and remaining dynamic routes/inaccessible/unsupported paths. With incomplete inventory it never claims repository-wide coverage. `MAX_INVENTORY_BATCHES=8` is independent of Finder/investigation budgets; an exhausted inventory may still lead to a partial security scan. `MODE=smoke` skips Inventory and still launches exactly one Files Finder; `discovery` may inventory. `GOAL=count` changes **only** when to stop after Verifier confirmations, not the inventory or Finder plan. No persistent coverage database exists and `findings.txt` is unchanged.

To verify a real native delegation, run `tests/manual/surface-inventory.md` in Codex CLI. Node tests check only the TSV grammar and fixture/ledger contracts; they **cannot** prove native spawn/read behavior or LLM source-analysis correctness.

## Source quote anchors (0.6.0)

**Every delegated role** emits a TARGET-relative path plus an exact distinctive one-line source quote, rather than a model-guessed line number. Inventory emits [quote-anchored TSV](schemas/surface-inventory.lines.md), Finder emits simple [FINDING/FILE/WHY/CODE text blocks](schemas/finder-results.lines.md), and Map/Investigator/Verifier use `quote` instead of `line` in their JSON evidence fields. Root checks that each quote matches exactly one line of the authorized file, then derives real line numbers for existing history keys `file:line SEC-ID` and user reports. Ambiguous or missing quotes never count as source evidence or completed review. [Validation rules](references/source-quote-anchors.md).

## Reporting and persistent history

By default, the report is **returned in Codex**, with Surface coverage and confirmed findings (if any), evidence, exclusions, actual inspected and unexamined scope, consumed budgets, and a stop reason. It does not create a file unless requested. The installed package and Codex cache are read-only during audit. Optional file output is restricted to a sandbox-approved data directory **outside** the target and plugin, such as `~/.security-auditor/reports/<project-key>/`.

When a secret is found, the local Codex report (and an explicitly requested local `OUTPUT` report) shows its **complete value** as read from source, with `Warning: Rotate if active.` beside it. Finder/Investigator/Verifier handoffs contain locations and evidence, not repeated secret strings. A literal alone does **not** prove an active credential or confirmed vulnerability; those decisions still require independent evidence. Local reports with secrets should not be shared as-is. There is no redaction option.

`SCAN_MODE=FullScan` and `SCAN_MODE=IncrementalScan` are available only with MODE=full. They require a writable, approved, persistent per-project history path, e.g. `~/.security-auditor/findings/<project-key>/findings.txt`, where the stable project key is based on the target root. `FullScan` validates and resets once before delegation; `IncrementalScan` requires existing history and never silently becomes a new FullScan. Without SCAN_MODE, smoke/discovery/full remain stateless. History rows use the unchanged format:

```text
src/FileService.cs:40 SEC-031
```

Reviewed keys are exact `file:line SEC-ID` matches, not coverage indicators. Different SEC IDs at a location stay distinct. Root updates history immediately after Investigator `not_issue` or Verifier `confirmed`/`false_positive`, not after inconclusive work. On inaccessible data directory, missing IncrementalScan history, symlink/path escape or write failure the audit returns `BLOCKED`; it does not bypass sandbox restrictions. Use a **different FINDINGS_FILE per project**.

## Failure handling and verification

A plugin listed by the CLI only establishes *discovery*, not functioning delegation. The host must offer a native generic spawn/wait interface with fresh child context; otherwise `$security-audit` reports `BLOCKED` and must not mimic the workflow in one thread. Codex Desktop may differ from CLI. Inspect the **actual trace** for native spawn, returned agent ID, wait, absolute ROLE_SKILL reading, subsequent Finder/Investigator/Verifier, and no target writes. Do not regard a narrative claiming that agents ran as a smoke pass.

Automated CI runs installer behavior and surface-inventory contract/ledger fixture tests (`node --test tests/*.test.mjs`) against an isolated fake Codex CLI. It does not assert phrases in Skills or claim to validate agent semantics. For optional **manual Ollama evaluation** (not a full audit), use `node tests/prompt-evals/run.mjs --models gpt-oss:latest --judge-model gpt-oss:latest`; only the optional LLM judge evaluates meaning. Without `--judge-model`, the runner checks **wire-format/schema validity only**, so `FORMAT PASS` is not a semantic success. Results are stored under `.security-audit/prompt-evals.json`. Neither evaluation runs in CI.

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

Confirm Map (if useful), Finder → Investigator → Verifier, budget and limitations, immutable target, and separate installed skill paths. Exact native trace validation is required; static tests and Codex plugin listing cannot replace it.
