---
name: security-scanner
description: Launch SecurityAuditor's single standard V2 audit pipeline from any host workspace.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Use the absolute path of the loaded Skill from Codex Skill metadata. Strip its final `/skills/<name>/SKILL.md` suffix. The remaining directory contains `skills/`, `references/` and `rules/`. Verify the loaded file and those resources there. If that path is unavailable, return BLOCKED. Never infer it from the workspace or search another installed version.

2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including folder, natural-language wording and all explicit supported options unchanged. It owns scope, goals, history and the complete fixed V2 pipeline. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner TARGET="/path/to/project" SCOPE=src
$security-scanner GOAL=count COUNT=3
$security-scanner GOAL=type TYPE="Path Traversal" COUNT=1
$security-scanner SCAN_MODE=IncrementalScan
```

V2 is the only audit algorithm. There is no public algorithm selector.

Use the Skill in Codex CLI via $security-scanner.
