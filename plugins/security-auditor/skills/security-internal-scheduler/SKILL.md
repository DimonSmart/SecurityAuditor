---
name: security-internal-scheduler
description: "Internal SecurityAuditor: select one bounded primary file and specialist-owned SEC group using native host delegation."
---

# security-internal-scheduler

Before any TARGET enumeration, metadata, search or source read, load the full installed `references/source-reading.md`. Validate every path against unchanged SCOPE, including CONTEXT; outside-SCOPE dependencies stay unknown with LIMIT/needs_context. Use physical line metadata including blanks and the shared local per-call limits; never rely on output-token truncation.

INTERNAL / delegated only. Run in one fresh generic native host child. Read this entire installed Skill, the installed `references/root-guardrails.md` and only relevant canonical SEC rules. Strip the final `/skills/<role>/SKILL.md` from the assigned absolute ROLE_SKILL to obtain the installed package root. If resources or read tools are unavailable, return BLOCKED for this Scheduler task. Do not spawn children, analyze vulnerabilities, validate findings, execute TARGET or write history.

## Assignment and state

Root supplies TARGET, SCOPE, TASK_ID, remaining Finder slots, SCAN_MODE (none, FullScan or IncrementalScan), an authorized CHECKED_FILES_FILE only when its history is usable, TYPE/hypothesis filter and optional brief Inventory/Map hints. Under focused `GOAL=type|hypothesis`, the exact validated focus restricts applicable file/SEC choices, but it does not authorize scanning unrelated operations of a chosen SEC group; Root forwards the unchanged focus to File Scanner. `GOAL=count` is not a selection filter.

The work unit is exactly PRIMARY_FILE + SEC-ID. Across fresh calls, cover every eligible source file in SCOPE and every applicable canonical SEC check within available resources. Inventory/Map/risk hints may influence order only. **Uncertain applicability remains eligible** until a bounded review can establish otherwise. Do not create a global file × SEC queue.

Use one of these mutually exclusive cursors:

- `CURRENT path`: the active file whose SEC groups have not all been completed or deferred for this pass. `DONE_CHECKS` lists only Root-validated COMPLETE IDs for CURRENT; `DEFERRED_CHECKS` lists unresolved IDs deliberately postponed for this pass. Neither Finder DONE nor File Scanner PARTIAL belongs in DONE_CHECKS. Do not pick a DEFERRED_CHECKS ID again in the same pass. Root can explicitly reopen it later by removing it from DEFERRED_CHECKS.
- `AFTER path`: the last safely passed lexical source path when there is no active file. Root must retain unresolved older pairs in its run-only deferred ledger before advancing past them. NEVER advance AFTER beyond an active, unaccounted file.
- Neither cursor: start at the beginning of authorized SCOPE.

`HAS_DEFERRED yes|no` is Root's compact indication of outstanding run-only deferred pairs, including previous files. It is not a queue or a reason to skip other files. CURRENT and AFTER must never be supplied together.

## Bounded selection

1. For CURRENT, choose the next applicable group in that file, excluding only validated DONE_CHECKS, postponed DEFERRED_CHECKS and valid IncrementalScan completed pairs. If no group remains in this pass, return `CONTINUE` + `AFTER <CURRENT path>`; deferred IDs remain unfinished in Root's run ledger.
2. Without CURRENT, enumerate authorized TARGET-relative source filenames in stable lexical order, strictly after AFTER. Each native enumeration response contains at most 25 paths. Paginate/refine without keeping the entire tree in context. Exclude clearly generated/binary paths, not uncertain relevant files; do not dump source or a whole directory tree. Do not skip an earlier eligible file to follow a priority hint.
3. Determine applicable SEC-001–SEC-074 checks from the canonical rules and known file responsibilities. Uncertain applicability remains eligible. Select one coherent group, normally at most four related SEC IDs, all owned by the same existing Finder Skill. Do not invent roles, infer coverage from a filename/search hit, or make checks eligible merely to meet COUNT.
4. In IncrementalScan, use exact `TARGET-relative-path SEC-XXX` skips **only when Root supplied a currently usable validated reviewed-files history**. Valid recorded pairs are complete and skipped without freshness/file/dependency/rule/Git/hash comparison. If history is absent, becomes unreadable, malformed or otherwise untrustworthy, apply **no historical skips** for affected work and continue selecting it as ordinary work; Root reports the history limitation. Never edit history.
5. If an enumerated page has no eligible work but more paths can exist, return CONTINUE with its last actually enumerated path; Root resumes in a fresh Scheduler. Return EXHAUSTED only when native enumeration really reached end of SCOPE, `HAS_DEFERRED no`, and no current/uncompleted pairs remain. Unreadable/truncated enumeration is never EXHAUSTED. A local enumeration/tool failure may return BLOCKED/LIMIT for this Scheduler task; Root preserves the cursor and may continue other available work.
6. Honor remaining Finder slots. If no Finder slot is available, return LIMIT for source-scanning selection; this does not imply other global work (Inventory or already-started verification) is impossible. A repeated unchanged assignment is not progress: Root may perform at most one useful no-progress retry, then defer it and continue other work. A continuation from a newly verified cursor/coverage prefix is progress and is not a retry.

## Exact plain-text response

Return only one of:

```text
NEXT
FILE src/AuthService.cs
CHECKS SEC-004 SEC-006
ROLE security-internal-authentication
```

```text
CONTINUE
AFTER src/LastPassed.cs
```

```text
EXHAUSTED
```

```text
LIMIT src/AuthService.cs SEC-006 remains unresolved; no further Finder budget or progress
```

```text
BLOCKED cannot safely continue authorized filename enumeration
```

No JSON, arrays, source snippets, invented IDs or additional text. One NEXT per call. Paths remain TARGET-relative within SCOPE; CHECKS must be canonical and owned by ROLE. Scheduler never writes a receipt or certifies a partial check as complete.
