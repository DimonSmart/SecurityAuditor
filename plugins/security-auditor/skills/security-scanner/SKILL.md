---
name: security-scanner
description: Launch SecurityAuditor's single standard V2 audit pipeline from any host workspace.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Claude Code substitutes the installed plugin path in this loaded Skill: `${CLAUDE_PLUGIN_ROOT}`. Use that expanded absolute path as the package root; verify the exact installed Skill and resources there. If unresolved, relative or unavailable, return BLOCKED. Do not expect that variable in a shell environment. Forward concrete absolute ROLE_SKILL paths to children.

2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including folder, natural-language wording and all explicit supported options unchanged. It owns scope, goals, history and the complete fixed V2 pipeline. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
/security-auditor:security-scanner TARGET="/path/to/project"
/security-auditor:security-scanner TARGET="/path/to/project" SCOPE=src
/security-auditor:security-scanner GOAL=count COUNT=3
/security-auditor:security-scanner GOAL=type TYPE="Path Traversal" COUNT=1
/security-auditor:security-scanner SCAN_MODE=IncrementalScan
```

V2 is the only audit algorithm. There is no public algorithm selector.

Use the namespaced Skill in Claude Code via /security-auditor:security-scanner.
