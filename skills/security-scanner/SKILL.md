---
name: security-scanner
description: Launch SecurityAuditor from any Codex workspace. Supports full, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the absolute path of this loaded `skills/security-scanner/SKILL.md` from Codex Skill metadata (not cwd, a Git checkout, an assumed home directory or a guessed cache path).
2. Read `../security-audit/SKILL.md` from the same installed package in full, then execute **its** bootstrap, validation, native subagent workflow, target read-only restrictions, budgets, history and reporting. If the loaded path or canonical Skill cannot be verified, return `BLOCKED` rather than doing an ad-hoc scan.
3. Forward explicit `MODE`, `SCAN_MODE`, `TARGET`, `SCOPE`, `GOAL`, `COUNT`, `FINDINGS_FILE` and other supported options unchanged. Explicit parameters always take precedence.
4. Treat an unambiguous request for **"full scan" / "полное сканирование"** as `MODE=full SCAN_MODE=FullScan`, and **"incremental scan" / "инкрементальное сканирование"** as `MODE=full SCAN_MODE=IncrementalScan`, unless explicit parameters override this shorthand. In all other cases retain the canonical Skill's mode selection and validation, including its bounded discovery default. An incremental scan without prior history is `BLOCKED`, never silently converted to full.
5. Operate in the current Codex project by default, not the installed plugin directory. Do not spawn a wrapper child, modify the project, or use legacy registered agent types. All actual work must follow the canonical Skill.

Invocation examples:

```text
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

In Codex CLI, use `$security-scanner` directly or choose `security-scanner` in `/skills`. `/security-scanner` is not a built-in Codex CLI slash command.
