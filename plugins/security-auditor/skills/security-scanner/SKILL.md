---
name: security-scanner
description: Launch SecurityAuditor from any host workspace. Supports full, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Use the actual absolute loaded Skill path in Codex Skill metadata, and derive the package root two directories above the Skill's directory file location (the parent of `skills/`). Verify the exact installed Skill and resources there; never guess a cache location or use cwd. If metadata is absent, return BLOCKED.
2. Read `../security-audit/SKILL.md` from the same installed package in full, then execute **its** bootstrap, validation, native subagent workflow, target read-only restrictions, budgets, history and reporting. If the loaded path or canonical Skill cannot be verified, return `BLOCKED` rather than doing an ad-hoc scan.
3. Forward explicit `MODE`, `SCAN_MODE`, `TARGET`, `SCOPE`, `GOAL`, `COUNT`, `FINDINGS_FILE` and other supported options unchanged. Explicit parameters always take precedence.
4. Treat an unambiguous request for **"full scan" / "полное сканирование"** as `MODE=full SCAN_MODE=FullScan`, and **"incremental scan" / "инкрементальное сканирование"** as `MODE=full SCAN_MODE=IncrementalScan`, unless explicit parameters override this shorthand. In all other cases retain the canonical Skill's mode selection and validation, including its bounded discovery default. An incremental scan reuses only valid available history. If prior history is unavailable or invalid, keep the requested IncrementalScan label, apply no unsafe historical skips, continue scanning available work, and report history reuse/persistence as unavailable.
5. Operate in the current project by default, not the installed plugin directory. Do not spawn a wrapper child, modify the project, or use legacy registered agent types. All actual work must follow the canonical Skill.

Invocation examples:

```text
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

Use the Skill in Codex CLI via $security-scanner.
