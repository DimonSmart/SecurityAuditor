# SecurityAuditor

**Pure native Codex agents** for security review. No Python dispatcher, no custom task scheduler, no file × SEC Cartesian-product scan, and no executable scanner runtime.

All **74 original security rules** are preserved in [rules/security-code-audit-checklist.md](rules/security-code-audit-checklist.md).

A compact [SEC → CWE reference](rules/sec-to-cwe.md) provides approximate weakness classifications for each internal check. It is informative only; agents must determine the CWE from confirmed evidence, not from the check ID alone. Specialist instructions live in `agents/`, Codex agent roles in `.codex/agents/`, and the executable workflow is the **Codex skill** `skills/security-audit/SKILL.md`, exposed under `.agents/skills/security-audit/`.

## Architecture

**Root Codex → optional security_map → Finder → Investigator → Verifier**, with optional bounded Inspector for related symbols. These are all normal Codex agents. Root coordinates with Codex's built-in spawn/wait tools; each role gets a separate context. Finder outputs are *candidates*, not verified vulnerabilities. Its [compact JSON contract](schemas/scan-result.schema.json) contains searched paths, coverage status, limitations, and `{file, line, check_id, reason}` candidates. Root Codex already knows the assigned category and scope, so Finders do not repeat them. Distinct SEC checks on one flow produce separate candidate entries, while confirmations are still deduplicated by underlying root cause.

For broad or unclear discovery/full audits, the mapper returns a compact [Finder priority map](schemas/threat-model.schema.json): up to six observed `{scope, category, file, line, why}` search suggestions plus explicit limitations. The parent validates each source anchor and scope, forwards only short unverified hints to each role, and retains explicit uncertainty. Mapping is skipped in smoke and usually unnecessary for narrow single-type or hypothesis checks. It never establishes a vulnerability or overrides the requested scope; Finder, Investigator and Verifier must recheck source evidence. No new runtime or project execution is introduced.

Finder instructions are deliberately **self-contained and compact**: each native subagent receives its own canonical SEC definitions, goal and scope restrictions, evidence threshold, untrusted-map handling, read-only tool limits and strict JSON handoff. Shared rules are stated once per role rather than repeated across sections; no external prompt loader or extra file-read dependency is required.

Named roles are **not tools**. A call such as `security_map(...)` or `security_finder(...)` will fail. The root must call the native subagent creation tool with the exact `agent_type`, and avoid a full-history fork to preserve the selected role. If subagents are unavailable, stop with a diagnostic instead of silently changing the architecture.

## First experiment: GPT-6 Luna

A focused experiment checks only the **native delegation mechanism**, not the whole repository. It uses one `security_files` agent, one CSharpGit project, and one report.

From the SecurityAuditor checkout on a machine with Codex CLI authenticated for OpenAI cloud models:

```bash
cd /Users/Dmitrii_Dorogoi/source/repos/SecurityAuditor
git pull --ff-only

codex exec \
  -m gpt-6-luna \
  -c 'model_provider="openai"' \
  -c 'model_reasoning_effort="low"' \
  -c 'agents.enabled=true' \
  -c 'agents.max_concurrent_threads_per_session=1' \
  --sandbox workspace-write \
  'Use the $security-audit skill in smoke mode. TARGET=/Users/Dmitrii_Dorogoi/source/repos/CSharpGit; SCOPE=src/CSharpGit.Git; OUTPUT=.security-audit/luna-smoke.md. Spawn exactly one native security_files subagent without a full-history fork, wait for its actual result, save the report, and stop. No other agents, no Python.'
```

This invokes **Codex directly**. It must yield an actual native spawn and wait trace before a report is considered successful. A `security_files` function call is not success.

The cloud run can send reviewed code excerpts to the provider. Use only a repository you are authorized to analyze this way. Model availability in the local Codex CLI depends on your authentication and configuration.

## After smoke passes

A separate bounded discovery experiment can invoke `$security-audit` in discovery mode with a limited scope. Only after successful discovery should you try the full Finder → Investigator → Verifier workflow. Stop rather than creating tens of thousands of requests.


## Goal-driven full audits

Optional goals work with the existing native Finder → Investigator → Verifier roles; **no new scanner/runtime**:

- `GOAL=count COUNT=3` — find up to three **unique confirmed** vulnerabilities, or stop at the budget.
- `GOAL=type TYPE="SQL Injection" COUNT=1` — search the specified type (SQL injection maps to SEC-015, with a SQL-only subtype filter). `TYPE=SEC-031` works too. `COUNT` defaults to 1.
- `GOAL=hypothesis HYPOTHESIS="FileService.DeleteFile permits Path Traversal"` — confirm, refute or report uncertainty about exactly one suspicion.

Example (execute from the SecurityAuditor checkout):

~~~bash
codex exec \
  -c 'agents.enabled=true' \
  --sandbox workspace-write \
  'Use the $security-audit skill. MODE=full; TARGET=/path/to/MyApp; SCOPE=src; GOAL=count; COUNT=3; MAX_WAVES=4; MAX_INVESTIGATIONS=12; OUTPUT=.security-audit/find-three.md. Native Codex subagents only; read-only target.'
~~~

Default limits: four bounded Finder waves (up to two scopes each) and twelve distinct candidate investigations; set `MAX_WAVES` / `MAX_INVESTIGATIONS` to explicit positive integers to override. Only Verifier `confirmed` findings with a proven entry → input → sink → impact chain count. The report records searched/unexamined scope, duplicate and rejected candidates, remaining gaps and the stop reason. A numerical target is **not a guarantee** that a vulnerability exists; empty or partial results must never be reported as proof of security. `smoke` and `discovery` continue to work as before and do not verify findings.

## FullScan and IncrementalScan: optional reviewed-findings history

For `MODE=full`, use `SCAN_MODE=FullScan` to start the audit with a **clean history**, or `SCAN_MODE=IncrementalScan` to skip already reviewed findings **before investigation** and append newly completed reviews. These are parent Codex instructions, not new agents, executable methods or JSON contracts. Without `SCAN_MODE`, the existing full workflow remains stateless; `smoke` and `discovery` do not use history.

Run from the SecurityAuditor checkout to seek up to five findings, and then up to five **new** findings:

```bash
codex exec -c 'agents.enabled=true' --sandbox workspace-write \
  'Use the $security-audit skill. MODE=full; SCAN_MODE=FullScan; TARGET=/repos/MyApp; SCOPE=src; GOAL=count; COUNT=5; MAX_WAVES=4; MAX_INVESTIGATIONS=12; FINDINGS_FILE=.security-audit/myapp-findings.txt; OUTPUT=.security-audit/myapp-full.md'

codex exec -c 'agents.enabled=true' --sandbox workspace-write \
  'Use the $security-audit skill. MODE=full; SCAN_MODE=IncrementalScan; TARGET=/repos/MyApp; SCOPE=src; GOAL=count; COUNT=5; MAX_WAVES=4; MAX_INVESTIGATIONS=12; FINDINGS_FILE=.security-audit/myapp-findings.txt; OUTPUT=.security-audit/myapp-incremental.md'
```

By default history is `.security-audit/findings.txt` **in SecurityAuditor**, not the target. For multiple target repositories, choose a **different `FINDINGS_FILE` per project**. Both history and `OUTPUT` must be different files inside this checkout's ignored `.security-audit/`, with no path traversal or symlink escapes. FullScan truncates history once at start; IncrementalScan creates missing history or preserves existing records.

The history is a simple UTF-8 text file, one reviewed finding per line:

```text
src/Auth.cs:42 SEC-006
src/FileService.cs:40 SEC-031
src/FileService.cs:40 SEC-033
```

A key is `file:line SEC-ID`: TARGET-relative normalized path with `/`, **actual source line**, specific SEC check ID. **Prefer a method's declaration line** to its suspicious call line, so repeated same-SEC-ID calls within a method share one entry; distinct SEC IDs remain distinct. Overloaded methods use their different declaration lines. For constructors, properties, local functions and other named constructs, prefer declaration lines; otherwise use Finder's evidenced line. History deliberately stores no status, severity, description or proof; a line means **reviewed**, not vulnerable or safe.

After an Investigator `not_issue` or independent Verifier `confirmed` / `false_positive`, Root Codex appends the key **immediately**, verifies the write and retains the result across interruptions. Finder candidates, Investigator `needs_context`, Verifier `needs_verification`, invalid JSON and unfinished reviews are not stored. `COUNT` starts at zero for each run and counts only new unique confirmed vulnerabilities. Existing audit reports continue to include evidence, scope limitations, budgets and `stop_reason`, plus `scan_mode`, `previous_findings`, `known_candidates_skipped`, `new_reviewed_findings`, `new_confirmed`, `new_false_positives`, `new_not_issues` and `history_total`.

**Intentional v1 limitations:** source line shifts or moving code between files may rediscover old issues; different same-SEC-ID flaws inside one method may be merged; significant edits can require a fresh FullScan. No AST, fuzzy matching, Git diff fingerprints, or history of inspected files. Manual editing of `findings.txt` can re-open or suppress previously reviewed findings, but history does not prove code coverage or security.

## Files and safety

- `AGENTS.md` — invariant rules and safety requirements.
- `skills/security-audit/SKILL.md` — workflow and smoke/discovery/full modes.
- `.codex/agents/security_*.toml` — the 10 Finders, compact threat mapper, investigator, inspector and verifier.
- `schemas/threat-model.schema.json` — bounded, strict Map → parent contract.
- `agents/` — specialist reference material.
- `.security-audit/` (gitignored) — output reports and optional `findings.txt` histories.
- `rules/security-code-audit-checklist.md` — original 74 checks.

The target repository is read-only. Never run its code, compile it, access production systems or disclose credentials. No candidate or lack of candidates proves that a system is secure.

Older audit runs produced by the Python-based implementation remain in the ignored local directory; they are historical files, not part of the new execution path.

## Prompt regressions (test-only)

The code in tests/prompt-evals/ is a **standalone test harness**, not a security scanner,
agent orchestrator or part of the Codex audit workflow. It uses nine synthetic C# role-comprehension scenarios (including threat mapping), never checks out or runs the target project and never spawns agents.
Structural tests run offline with Node.js 22+ (no packages):

    node --test tests/prompt-evals/contracts.test.mjs

With local Ollama running on the machine hosting the models, run the six
role-comprehension scenarios against three models:

    node tests/prompt-evals/run.mjs --models gpt-oss:latest,qwen3-coder:latest,qwen3.8:27b --judge-model gpt-oss:latest

Set OLLAMA_BASE_URL (default: http://127.0.0.1:11434/v1) and
SECURITY_AUDIT_EVAL_TIMEOUT_MS as needed. The run checks strict JSON role
schemas, source-evidence-specific deterministic expectations and optionally an
LLM semantic judge (--judge-model); invalid JSON gets at most one formatting-only
retry. The report is stored under ignored .security-audit/prompt-evals.json.
A nonzero exit status means at least one case failed. The judge is a heuristic,
not a proof of security; inspect false positives and repeat runs before ranking
models. The offline CI checks schemas only and does not require Ollama.
