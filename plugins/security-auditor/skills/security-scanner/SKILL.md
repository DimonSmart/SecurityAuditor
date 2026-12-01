---
name: security-scanner
description: Launch SecurityAuditor from any host workspace. Supports full, incremental, discovery and smoke security scans; routes to the canonical security-audit Skill.
---

# SecurityAuditor launcher

This is a user-facing alias for the canonical `security-audit` Skill in **this same installed plugin**. It is not a second scanner and must not duplicate or replace audit logic.

1. Resolve the actual installed package root and this loaded Skill using the host adapter below; never use cwd or guess the cache path.

Use the absolute path of the loaded Skill from Codex Skill metadata. Strip its final `/skills/<name>/SKILL.md` suffix. The remaining directory contains `skills/`, `references/` and `rules/`. Verify the loaded file and those resources there. If that path is unavailable, return BLOCKED. Never infer it from the workspace or search another installed version.
2. Read `../security-audit/SKILL.md` in full. Follow its bootstrap with the **original user request** including the folder, natural-language wording and all explicit options unchanged. It owns mode selection, defaults, validation and the entire audit. Use the same host session. If the loaded path or canonical Skill cannot be verified, return `BLOCKED`.

Invocation examples:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

Use the Skill in Codex CLI via $security-scanner.
