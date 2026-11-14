---
name: security-internal-file-scanner
description: "Internal stage-2 preflight only: prove genuine nested Codex delegation to a Finder before enabling the File Scanner workflow."
---

# security-internal-file-scanner (nested delegation preflight only)

**NOT YET A PRODUCTION FILE SCANNER.** This temporary, delegated-only Skill exists exclusively to test native Root → File Scanner → Finder delegation before changing the full-audit Root workflow. Reject ordinary file-scan assignments with `BLOCKED: File Scanner workflow not enabled; native nesting preflight pending`. Do not claim that Stage 2 is implemented.

For a concrete `PROBE=nested-finder` assignment from the controlling Codex Root, require actual installed absolute ROLE_SKILL path, TARGET, bounded SCOPE, PRIMARY_FILE, TASK_ID and MAX_MAP_SOURCE_BYTES (default 8192). Read this whole Skill and installed references/root-guardrails.md. Resolve the installed package root from this Skill, not TARGET or cwd. Keep TARGET read-only; do not execute it or write history.

1. Confirm that PRIMARY_FILE is an authorized TARGET-relative path inside SCOPE. The probe is one small file or an explicitly bounded `RANGES PRIMARY_FILE:first-last` slice. Do not expand SCOPE or choose SEC categories.
2. Using the host's actual **native generic Codex child-agent spawn**, delegate exactly one fresh `security-internal-files` Finder. Give its absolute installed `skills/security-internal-files/SKILL.md`, TARGET, SCOPE, TASK_ID, PRIMARY_FILE, bounded FILES/RANGES, `allowed_check_ids=SEC-029 SEC-030 SEC-031 SEC-032 SEC-033 SEC-034 SEC-035`, cumulative source-byte cap and the instruction to read its full installed Skill first. Use no inherited transcripts (`fork_turns: "none"` only if supported). Never invent a child ID, use a registered security_* type or substitute a simulated response.
3. Wait for the actual child handle. Inspect the native returned child response AND the host-visible native numbered source-read tool calls/outputs and truncation indicators. Validate that the response comes from the spawned child and that its claimed source locations were actually read. Do not treat Finder hypotheses as confirmed vulnerabilities. If the host cannot expose the required nested tool traces, the probe is **not passed**.
4. Return only the compact lines below. Report PASS solely on actual spawn, wait, output and usable native source-read trace. A malformed/no-result Finder or missing trace means BLOCKED, not an inferred success.

```text
PROBE nested-finder
FILE src/Files.cs
CHILD <real native child id>
RESULT received
TRACE visible-numbered-reads
STATUS PASS
```

On any failure return `BLOCKED: <specific failure at spawn, wait, Skill load, child output or native trace>`. No JSON, copied source, invented identifiers, additional agents or report/history writes. This probe does not replace existing MODE=smoke (which still delegates exactly one Finder directly).
