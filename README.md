# SecurityAuditor

**Pure native Codex agents** for security review. No Python dispatcher, no custom task scheduler, no file × SEC Cartesian-product scan, and no executable scanner runtime.

All **74 original security rules** are preserved in [rules/security-code-audit-checklist.md](rules/security-code-audit-checklist.md).

A compact [SEC → CWE reference](rules/sec-to-cwe.md) provides approximate weakness classifications for each internal check. It is informative only; agents must determine the CWE from confirmed evidence, not from the check ID alone. Specialist instructions live in `agents/`, Codex agent roles in `.codex/agents/`, and the executable workflow is the **Codex skill** `skills/security-audit/SKILL.md`, exposed under `.agents/skills/security-audit/`.

## Architecture

**Root Codex → optional security_map → Finder → Investigator → Verifier**, with optional bounded Inspector for related symbols. These are all normal Codex agents. Root coordinates with Codex's built-in spawn/wait tools; each role gets a separate context. Finder outputs are *candidates*, not verified vulnerabilities.

For broad or unclear discovery/full audits, the mapper performs one bounded architecture reconnaissance and returns a compact [threat model](schemas/threat-model.schema.json): up to five evidenced trust-boundary hypotheses, affected assets/actors and prioritized Finder scope/category pairs. The parent validates the map, forwards only relevant boundary hints to each role, and retains explicit uncertainty. Mapping is skipped in smoke and usually unnecessary for narrow single-type or hypothesis checks. It never establishes a vulnerability or overrides the requested scope; Finder, Investigator and Verifier must recheck source evidence. No new runtime or project execution is introduced.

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

## Files and safety

- `AGENTS.md` — invariant rules and safety requirements.
- `skills/security-audit/SKILL.md` — workflow and smoke/discovery/full modes.
- `.codex/agents/security_*.toml` — the 10 Finders, compact threat mapper, investigator, inspector and verifier.
- `schemas/threat-model.schema.json` — bounded, strict Map → parent contract.
- `agents/` — specialist reference material.
- `.security-audit/` (gitignored) — output reports, including `luna-smoke.md`.
- `rules/security-code-audit-checklist.md` — original 74 checks.

The target repository is read-only. Never run its code, compile it, access production systems or disclose credentials. No candidate or lack of candidates proves that a system is secure.

Older audit runs produced by the Python-based implementation remain in the ignored local directory; they are historical files, not part of the new execution path.

## Prompt regressions (test-only)

The code in tests/prompt-evals/ is a **standalone test harness**, not a security scanner,
agent orchestrator or part of the Codex audit workflow. It uses six synthetic C# role-comprehension scenarios (including threat mapping), never checks out or runs the target project and never spawns agents.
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
