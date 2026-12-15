# SecurityAuditor checkout development instructions

SecurityAuditor is a portable declarative plugin. Orchestrated audit entry point: `src/skills/security-audit/SKILL.md`. Autonomous Fast Scan entry point: `src/skills/security-fast-scan/SKILL.md`. Delegated role instructions have **one source of truth**: `src/skills/security-internal-*/SKILL.md`. Do not restore `.codex/agents/security_*.toml` or require registered role types.

When developing this repository, read `src/references/root-guardrails.md` and the canonical SEC rules. The orchestrated public Skill loads those installed guardrails explicitly; the self-contained Fast Scan Skill retains target safety without inheriting orchestration steps. Never depend on this checkout's AGENTS.md being loaded into a different project.

This is a declarative-only repository (ENG-0003): do not add executable audit runtime, custom checkpoint/runtime helpers or executable audit tests; development-only packaging, validation, and maintenance scripts are allowed. The target is read-only. For orchestrated audits, use the platform's native generic subagents only, or report BLOCKED when unavailable. Fast Scan does not require delegation. The package root is resolved through the generated host adapter; never infer it from cwd or an installed cache version.

<!-- idd:project:start -->
## Intent-Driven Development
Project product intent: `.idd/intent/`. Use installed IDD skills for intent/implementation/verification if available; never simulate them. Preserve existing product requirements and external sources.
<!-- idd:project:end -->

Canonical sources are in `src/`; adapters and manifest templates in `platforms/`; use `scripts/Build-Plugins.ps1` to generate `dist/`. Never edit generated artifacts. No scripts ship in a plugin.
