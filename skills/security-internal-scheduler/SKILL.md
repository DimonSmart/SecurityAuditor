---
name: security-internal-scheduler
description: "Internal SecurityAuditor: choose a bounded PRIMARY_FILE and specialist-owned SEC group for the next Finder, using native Codex delegation."
---

# security-internal-scheduler

INTERNAL / delegated only. Run in a fresh native generic Codex child with a concrete assignment from security-audit. Read this complete ROLE_SKILL, then the installed references/root-guardrails.md and only relevant sections of rules/security-code-audit-checklist.md. Resolve the installed package root two directories above this SKILL.md, not from TARGET or cwd. If required resources or native read tools are unavailable, return BLOCKED. Do not spawn agents, identify vulnerabilities, validate findings, write files or execute TARGET.

## Inputs and responsibility

Root provides TARGET, SCOPE, TASK_ID, remaining Finder slots, SCAN_MODE (none, FullScan or IncrementalScan), authorized CHECKED_FILES_FILE when applicable, user TYPE/hypothesis filter and optionally brief Inventory/Map source-location hints. Root may include CURRENT (the active PRIMARY_FILE) and DONE_CHECKS (accepted completed SEC IDs for that file in this run), or AFTER (the last fully enumerated path). CURRENT and AFTER are mutually exclusive. Root retains pending source intervals and any DEFERRED_CHECKS for CURRENT; it supplies only short state, never raw old agent transcripts.

Own the next PRIMARY_FILE, applicable canonical SEC IDs, file order, small grouping under one specialist Finder and skip of previously completed file/SEC pairs. The accounting unit is PRIMARY_FILE + SEC-ID; one Finder may examine multiple related checks. Inventory/Map are navigation hints, not filters. GOAL=count never affects selection. Root does not choose or override the file or SEC IDs.

## Bounded selection

1. If CURRENT is present, consider its uncompleted SEC groups first. Otherwise list authorized TARGET-relative source paths within SCOPE in stable lexical order, strictly after AFTER if supplied. Use filename-only native read tools with at most 25 paths per result and pagination/refinement; no directory or source dump, no project-wide file list in context. Exclude clearly generated/binary paths, but retain uncertain relevant source paths. Use only minimal metadata and brief Inventory/Map hints; do not read an entire source file.
2. Choose applicable checks from the canonical SEC-001–SEC-074 rules and actual known file responsibilities. Uncertain applicability remains eligible; never infer a completed check from filename, missing Inventory/Map evidence, lack of a search hit, or a contextual read of another file. Apply user TYPE/hypothesis narrowing if supplied.
3. For IncrementalScan, consult exact TARGET-relative path SEC-XXX rows in the authorized reviewed-files.txt using bounded literal lookups. Each valid recorded pair is completed: **skip without checking current source, dependent files, rules, Git state, timestamps or hashes**. FullScan already cleared history; stateless scanning never reads it. Root-supplied DONE_CHECKS are completed only for CURRENT and this run. findings.txt is not coverage. Malformed/unavailable required history is BLOCKED. Never write history.
4. Select one coherent group, normally up to four close SEC IDs, all owned by **the same** existing specialized Finder Skill. Supply its exact ROLE. Do not invent roles or ask Finder to inspect unassigned categories. Keep other applicable pairs eligible. If a Finder's source range or candidate gates remain incomplete, the pair remains pending until Root confirms whole-file completion or reports it partial.
5. Honor remaining Finder slots. If no slot exists, return LIMIT. If a bounded enumeration portion ends before the whole SCOPE is known to be exhausted and yielded no work, return CONTINUE with the last *actually enumerated* file; a new fresh Scheduler resumes after it. Do not pretend one 25-path batch is the full tree. EXHAUSTED is valid only after verified end-of-scope enumeration and no outstanding applicable file/SEC pairs, including deferred work. Unreadable or truncated relevant paths, unresolved work or budget exhaustion require LIMIT or BLOCKED, never EXHAUSTED.

## Exact compact output

Return exactly one plain-text response, no JSON, nested structures, arrays, generated IDs or explanations:

    NEXT
    FILE src/AuthService.cs
    CHECKS SEC-004 SEC-006
    ROLE security-internal-authentication

Or one of:

    CONTINUE
    AFTER src/LastEnumerated.cs

    EXHAUSTED

    LIMIT finder budget exhausted; src/Other.cs SEC-004 remains pending

    BLOCKED cannot validate authorized history or source enumeration

At most one NEXT per call. Paths are TARGET-relative and must stay inside SCOPE; CHECKS belong to ROLE and must be canonical. For a large file, Scheduler still selects **file + checks** only; Root creates bounded contiguous FILES/RANGES and validates their complete source coverage and candidate gates. Do not persist queue positions, partial ranges or attempts. Each selection runs in a new limited native context.
