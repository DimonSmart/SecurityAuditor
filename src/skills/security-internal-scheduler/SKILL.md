---
name: security-internal-scheduler
description: "Internal SecurityAuditor: select one bounded primary file and specialist-owned SEC group using native host delegation."
---

# security-internal-scheduler

INTERNAL / delegated only. Run in one fresh generic native host child. Read this
entire installed Skill, `references/root-guardrails.md`,
`references/source-reading.md` and relevant canonical SEC rules. Strip the final
`/skills/<role>/SKILL.md` from assigned ROLE_SKILL for the package root. Validate
TARGET/SCOPE before every path operation. Use physical EOF and bounded tools.
Unavailable instructions/read tools block this task. Do not spawn children,
analyze findings, execute TARGET or write history or priority files.

## Assignment

Root supplies TARGET, SCOPE, TASK_ID, remaining Finder slots, GOAL/focus fields,
SCAN_MODE and a usable CHECKED_FILES_FILE only when history is validated. Focused
GOAL=type|hypothesis restricts checks and flows. GOAL=count changes only stopping.

ORDER is content_priority, file_type_priority or lexical (omission retains lexical compatibility). Both priority strategies use the same numeric page protocol. Apply `rules/file-eligibility.md` and the test selection supplied by Root to every new primary.
For priority read `references/file-priority.md`. Root supplies the immutable
QUEUE_FILE, QUEUE_COUNT and either QUEUE_AFTER (initially zero) or CURRENT with
CURRENT_POSITION. With CURRENT read only that row and verify its path and position.
Otherwise read at most 25 queue rows per response and validate the expected
page length, positions, paths and scores. Any unavailable/inconsistent queue input
returns FALLBACK. Never repair, rebuild, sort or append to the queue.

For lexical order use CURRENT or AFTER (the last passed lexical path), or neither
to start at the beginning. Apply the enumeration eligibility policy in
`references/file-priority.md`. The two cursor types cannot be interchanged.

CURRENT is the active file. DONE_CHECKS contains its accepted COMPLETE IDs.
DEFERRED_CHECKS contains unresolved IDs postponed for this pass. Exclude both from
selection in CURRENT. HAS_DEFERRED yes means unresolved older pairs also remain
in Root's bounded references. It does not prevent selecting other files. Root can
explicitly reopen a deferred check. No global file × SEC queue.

## Selection

1. With CURRENT, select its next applicable group. If none remains in this pass,
   return CONTINUE with CURRENT_POSITION as QUEUE_AFTER for priority order, or
   CURRENT as AFTER for lexical order. Deferred work stays unfinished.
2. Without CURRENT, consume the next priority rows strictly after QUEUE_AFTER,
   or enumerate lexical paths strictly after AFTER. Apply the shared eligibility policy inside TARGET/SCOPE. Do not move
   a file ahead of the fixed queue because of Inventory/Map hints or a goal.
3. Choose normally at most four related applicable SEC-001–SEC-074 IDs owned by
   one existing Finder role. Uncertain applicability remains eligible. Inventory
   and Map can guide check ordering within the selected file. A keyword score
   never proves applicability, source coverage or a vulnerability.
4. IncrementalScan skips exact file/SEC pairs only from Root-validated usable
   history, without source/dependency/freshness checks. If history is unavailable,
   select those checks normally. Root may also supply actual current-run COMPLETE
   IDs for this file after a fallback restart. Never infer completion from its
   earlier priority position or score.
5. If a consumed page has no eligible work, return CONTINUE at its last examined
   queue position or lexical path. Do not advance beyond unfinished CURRENT.
   EXHAUSTED requires the actual end of the selected enumeration and no deferred
   or uncompleted pairs. In priority order the last consumed row equals
   QUEUE_COUNT, including zero for an empty queue. A short/unreadable page before
   that point returns FALLBACK. At verified end with deferred pairs return LIMIT with the pending reason. Never emit CONTINUE with the incoming cursor. A lexical enumeration error returns BLOCKED/LIMIT.
6. No remaining Finder slots means LIMIT for new source selection. A parent can
   still continue accepted pending investigations. Local failures follow the
   shared bounded retry/defer policy. Advancing a validated cursor is progress.

## Exact responses

One response, plain text. All paths are TARGET-relative. A priority NEXT includes
POSITION (the selected queue row). Lexical NEXT omits POSITION.

```text
NEXT
FILE src/AuthService.cs
CHECKS SEC-004 SEC-006
ROLE security-internal-authentication
POSITION 1
```

Priority continuation (lexical continuation uses AFTER plus a path instead)

```text
CONTINUE
QUEUE_AFTER 25
```

Other responses

```text
EXHAUSTED
```

```text
FALLBACK priority queue unavailable or incomplete
```

```text
LIMIT src/AuthService.cs SEC-006 remains unresolved; no Finder budget
```

```text
BLOCKED cannot safely continue lexical enumeration
```

FALLBACK asks Root for the next one-way strategy transition defined in the priority
reference. It earns no coverage and never means EXHAUSTED. Do not switch order
inside this child. No JSON, source snippets, additional text or invented IDs.
