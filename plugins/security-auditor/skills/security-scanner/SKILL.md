---
name: security-scanner
description: Launch SecurityAuditor from any host workspace. Supports full, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Claude Code substitutes the installed plugin path in this loaded Skill: `${CLAUDE_PLUGIN_ROOT}`. Use that expanded absolute path as the package root; verify the exact installed Skill and resources there. If unresolved, relative or unavailable, return BLOCKED. Do not expect that variable in a shell environment. Forward concrete absolute ROLE_SKILL paths to children.
2. Read `../security-audit/SKILL.md` from the same installed package in full, then execute **its** bootstrap, validation, native subagent workflow, target read-only restrictions, budgets, history and reporting. If the loaded path or canonical Skill cannot be verified, return `BLOCKED` rather than doing an ad-hoc scan.
3. Forward explicit `MODE`, `SCAN_MODE`, `TARGET`, `SCOPE`, `GOAL`, `COUNT`, `FINDINGS_FILE` and other supported options unchanged. Explicit parameters always take precedence.
4. Treat an unambiguous request for **"full scan" / "полное сканирование"** as `MODE=full SCAN_MODE=FullScan`, and **"incremental scan" / "инкрементальное сканирование"** as `MODE=full SCAN_MODE=IncrementalScan`, unless explicit parameters override this shorthand. In all other cases retain the canonical Skill's mode selection and validation, including its bounded discovery default. An incremental scan reuses only valid available history. If prior history is unavailable or invalid, keep the requested IncrementalScan label, apply no unsafe historical skips, continue scanning available work, and report history reuse/persistence as unavailable.
5. Operate in the current project by default, not the installed plugin directory. Do not spawn a wrapper child, modify the project, or use legacy registered agent types. All actual work must follow the canonical Skill.

Invocation examples:

```text
/security-auditor:security-scanner MODE=smoke
/security-auditor:security-scanner MODE=full SCAN_MODE=FullScan
/security-auditor:security-scanner MODE=full SCAN_MODE=IncrementalScan
/security-auditor:security-scanner MODE=full GOAL=count COUNT=3
```

Use the namespaced Skill in Claude Code via /security-auditor:security-scanner.
