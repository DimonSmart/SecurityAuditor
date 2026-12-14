---
name: security-scanner
description: Launch SecurityAuditor from any host workspace. Supports full, experimental fast, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

{{HOST_ROOT_RESOLUTION}}
2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including the folder, natural-language wording and all explicit options unchanged. It owns mode selection, defaults, validation and the entire audit. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
{{HOST_SCANNER_COMMAND}} TARGET="/path/to/project"
{{HOST_SCANNER_COMMAND}} MODE=fast PROFILE=standard
{{HOST_SCANNER_COMMAND}} MODE=smoke
{{HOST_SCANNER_COMMAND}} MODE=full SCAN_MODE=FullScan
{{HOST_SCANNER_COMMAND}} MODE=full SCAN_MODE=IncrementalScan
{{HOST_SCANNER_COMMAND}} MODE=full GOAL=count COUNT=3
```

{{HOST_INVOCATION_HELP}}
