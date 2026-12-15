---
name: security-internal-scheduler
description: "Internal SecurityAuditor: plan all check groups of one file in a single bounded native response."
---

# security-internal-scheduler

INTERNAL / delegated only. Run in one fresh generic native host child. Read this
entire installed Skill, `references/root-guardrails.md`,
`references/source-reading.md`, `references/scheduler-plan.md` and the canonical
SEC checklist and specialist ownership needed to classify its 74 checks. Strip
`/skills/<role>/SKILL.md` from ROLE_SKILL for the package root. Validate TARGET/SCOPE
before every path operation. Use bounded tools and genuine source evidence.
Unavailable instructions/read tools block this task. Do not spawn children,
analyze findings, execute TARGET, or write history or priority files.

## Assignment

Root supplies TARGET, original SCOPE, TASK_ID, FINDER_SLOTS, GOAL/focus,
SCAN_MODE and CHECKED_FILES_FILE only when history is validated. It may supply
bounded, validated current-run completed-pair references after a fallback restart.
GOAL=type|hypothesis restricts checks and flows. GOAL=count changes only stopping.

FINDER_SLOTS is the required nonnegative integer for the remaining current Finder
wave (0–2). Missing/invalid FINDER_SLOTS returns BLOCKED with that input error;
never interpret an omitted field as zero. HAS_DEFERRED is explicitly yes or no.

ORDER is content_priority, file_type_priority or lexical (omission means lexical). Both priority strategies use the same numeric page protocol. Apply `rules/file-eligibility.md` and the test selection supplied by Root to every new primary. For either priority order read
`references/file-priority.md`. Root supplies QUEUE_FILE, QUEUE_COUNT and
QUEUE_AFTER, initially zero. Read at most 25 rows and validate expected length,
positions, paths, content scores and file-type priorities. Any unavailable/inconsistent queue input returns
FALLBACK. Never repair, rebuild, sort or append to the queue.

For lexical order enumerate after AFTER, or from the beginning when absent. Read `references/file-priority.md` and `rules/file-eligibility.md` for the same filtered lexical enumeration, using BASE_FILE when validated and readable, otherwise native filtered enumeration. Preserve the resolved test selection (auto only if the public option was omitted) and original explicit roots. Never interpret a
queue position as a lexical cursor. HAS_DEFERRED yes indicates unfinished older
work retained by Root; it does not prevent selecting a later file.

Root invokes Scheduler only when there is no active accepted file plan.
CURRENT/DONE_CHECKS and the old one-group NEXT protocol are not used. Do not return
one group and expect Root to ask for the rest. The complete plan is one response.

## Selection

1. Validate the assignment, then check the next filename/cursor. At the actual
   enumeration end return EXHAUSTED if HAS_DEFERRED no, otherwise exactly
   `LIMIT deferred checks remain after enumeration end`. Return immediately in
   either case; do not apply the new-file budget rule at the end of enumeration.
   This end check needs no Finder slot.
2. Select the next eligible file in the fixed queue or lexical enumeration.
   If a file remains but FINDER_SLOTS is zero, return LIMIT for no Finder budget
   without planning new discovery. Root may still finish accepted investigations.
   Do not reorder files using Inventory/Map hints or a goal. Uncertain relevant
   source stays eligible. Inspect only the bounded source/context necessary for
   planning; do not perform a vulnerability investigation or read a large file
   fully just to decide applicability. Unknown applicability means include it.
3. Return every remaining applicable check for that file in ordered GROUP rows,
   each with 1–4 distinct SEC IDs owned by one existing Finder specialist. Use
   Inventory/Map hints to order groups. Use SKIP only under the exact rules in
   `references/scheduler-plan.md`. Account for all 74 IDs exactly once. Never
   truncate the plan to current execution budgets. GROUP is work, not coverage.
4. Return a PLAN even when all checks are legitimately skipped, so Root can
   validate exclusions before advancing the file cursor. The plan stays fixed
   while Root dispatches groups; no dynamic replanning or freshness tracking.
5. If an examined page contains no eligible file, return CONTINUE at its last
   examined queue position or lexical path, never the incoming cursor. Never claim exhaustion from a short
   or unreadable priority page. EXHAUSTED requires the actual enumeration end
   and HAS_DEFERRED no; otherwise return LIMIT for unresolved deferred work.
   A lexical enumeration error returns BLOCKED/LIMIT with its bounded path
   limitation. A failed selection is never evidence that a file was reviewed.

## Responses

Return exactly one complete PLAN under `references/scheduler-plan.md`, or one of
these control responses. No source dumps, JSON, extra commentary or invented IDs.

```text
CONTINUE
QUEUE_AFTER 25
```

Lexical CONTINUE uses `AFTER path` instead. It means only enumeration progress,
not completion of a file plan. Other responses are single lines:

```text
EXHAUSTED
FALLBACK priority queue unavailable or incomplete
LIMIT no Finder budget; unstarted source work remains
LIMIT deferred checks remain after enumeration end
BLOCKED cannot safely continue lexical enumeration
```

Use the no-budget LIMIT only when a next eligible file actually exists and
FINDER_SLOTS is zero. At enumeration end with HAS_DEFERRED yes use the deferred
LIMIT, even when FINDER_SLOTS is zero. These reasons are not interchangeable.

FALLBACK requests Root's next one-way strategy transition, never EXHAUSTED. Do not switch
order within this child. Local failures follow the shared bounded retry/defer
policy; no repeated plan generation after a plan has been accepted.
