---
name: security-scanner
description: Launch SecurityAuditor from any host workspace. Supports full, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Claude Code substitutes the installed plugin path in this loaded Skill: `${CLAUDE_PLUGIN_ROOT}`. Use that expanded absolute path as the package root; verify the exact installed Skill and resources there. If unresolved, relative or unavailable, return BLOCKED. Do not expect that variable in a shell environment. Forward concrete absolute ROLE_SKILL paths to children.
2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including the folder, natural-language wording and all explicit options unchanged. It owns mode selection, defaults, validation and the entire audit. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
/security-auditor:security-scanner TARGET="/path/to/project"
/security-auditor:security-scanner MODE=smoke
/security-auditor:security-scanner MODE=full SCAN_MODE=FullScan
/security-auditor:security-scanner MODE=full SCAN_MODE=IncrementalScan
/security-auditor:security-scanner MODE=full GOAL=count COUNT=3
```

Use the namespaced Skill in Claude Code via /security-auditor:security-scanner.
