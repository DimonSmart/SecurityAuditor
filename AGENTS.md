# SecurityAuditor checkout development instructions

SecurityAuditor is a portable Codex plugin. Audit entry point: `skills/security-audit/SKILL.md`. Delegated role instructions have **one source of truth**: `skills/security-internal-*/SKILL.md`. Do not restore `.codex/agents/security_*.toml` or require registered role types.

When developing this repository, read `references/root-guardrails.md` and the canonical SEC rules. During auditing from any installed package, the public Skill loads those installed guardrails explicitly. Never depend on this checkout's AGENTS.md being loaded into a different project.

This is a declarative-only repository (ENG-0003): do not add executable scripts, installers, code tests or custom checkpoint/runtime helpers. The target is read-only. Use Codex native subagents only, or report BLOCKED when unavailable. The package root is resolved from the loaded Skill file path; never infer it from cwd or an installed cache version.

<!-- idd:project:start -->
## Intent-Driven Development
Project product intent: `.idd/intent/`. Use installed IDD skills for intent/implementation/verification if available; never simulate them. Preserve existing product requirements and external sources.
<!-- idd:project:end -->
