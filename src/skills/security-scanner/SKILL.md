---
name: security-scanner
description: Launch SecurityAuditor's single standard V2 audit pipeline from any host workspace.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

{{HOST_ROOT_RESOLUTION}}

2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including folder, natural-language wording and all explicit supported options unchanged. It owns scope, goals, history and the complete fixed V2 pipeline. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
{{HOST_SCANNER_COMMAND}} TARGET="/path/to/project"
{{HOST_SCANNER_COMMAND}} TARGET="/path/to/project" SCOPE=src
{{HOST_SCANNER_COMMAND}} GOAL=count COUNT=3
{{HOST_SCANNER_COMMAND}} GOAL=type TYPE="Path Traversal" COUNT=1
{{HOST_SCANNER_COMMAND}} SCAN_MODE=IncrementalScan
```

The audit algorithm and mandatory Triage stage are fixed; there is no public MODE or TRIAGE option.

{{HOST_INVOCATION_HELP}}
