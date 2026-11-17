---
name: security-internal-scheduler
description: "Internal SecurityAuditor: select one bounded primary file and specialist-owned SEC group using native Codex delegation."
---

# security-internal-scheduler

Before any TARGET enumeration, metadata, search or source read, load the full installed `references/source-reading.md`. Validate every path against unchanged SCOPE, including CONTEXT; outside-SCOPE dependencies stay unknown with LIMIT/needs_context. Use physical line metadata including blanks and pre-display cumulative source-byte/line checks; never rely on output-token truncation.


INTERNAL / delegated only. Run in one fresh generic native Codex child. Read this entire installed Skill, the installed references/root-guardrails.md and only relevant canonical SEC rules. Package root is two levels above this Skill, never TARGET or cwd. If resources or read tools are unavailable, return BLOCKED. Do not spawn children, analyze vulnerabilities, validate findings, execute TARGET or write history.

## Assignment and state

Root supplies TARGET, SCOPE, TASK_ID, remaining Finder slots, SCAN_MODE (none, FullScan or IncrementalScan), authorized CHECKED_FILES_FILE when applicable, TYPE/hypothesis filter and optional brief Inventory/Map hints. Under focused `GOAL=type|hypothesis`, the exact validated focus restricts applicable file/SEC choices, but it does not authorize scanning unrelated operations of a chosen SEC group; Root forwards the unchanged focus to File Scanner. `GOAL=count` is not a selection filter. The work unit is exactly PRIMARY_FILE + SEC-ID; the response selects one file, one small SEC group and its Finder ROLE, for Root to pass unchanged to one File Scanner. GOAL=count is strictly a stopping condition at Root; it never changes selection.

Use one of these mutually exclusive cursors:

- `CURRENT path`: the active file whose SEC groups have not all been completed or deferred for this pass. `DONE_CHECKS` lists only Root-validated COMPLETE IDs for CURRENT; `DEFERRED_CHECKS` lists unresolved IDs deliberately postponed for this pass. Neither a Finder DONE nor a File Scanner PARTIAL belongs in DONE_CHECKS without verified whole-file/candidate gates. Do not pick a DEFERRED_CHECKS ID again in the same pass. Root can explicitly reopen it in a later fresh attempt by removing it from DEFERRED_CHECKS.
- `AFTER path`: the last safely passed lexical source path, used when there is no active file. It may be a fully closed file or the end of a verified no-work filename page. Root must retain unresolved older pairs in its run-only deferred ledger before advancing past them. NEVER advance AFTER beyond an active, unaccounted file.
- Neither cursor: start at the beginning of authorized SCOPE.

`HAS_DEFERRED yes|no` is Root's compact indication of outstanding run-only deferred pairs, including previous files. It is **not** a queue or a reason to skip other files. Root supplies only the current-file IDs, not its entire history. Missing flag is treated conservatively as yes when unresolved prior work is known. CURRENT and AFTER must never be supplied together.

## Bounded selection

1. For CURRENT, choose the next applicable group in that file, excluding only validated DONE_CHECKS, postponed DEFERRED_CHECKS and valid IncrementalScan completed pairs. If no group remains in this pass, return the normal two-line `CONTINUE` then `AFTER <CURRENT path>`; deferred IDs remain unfinished in Root's run ledger. This is not a whole-file completion claim.
2. Without CURRENT, enumerate authorized TARGET-relative source filenames in stable lexical order, strictly after AFTER. Each native tool response contains at most 25 paths. Paginate/refine without keeping the entire tree in context. Exclude clearly generated/binary paths, not uncertain relevant files; do not dump source or a whole directory tree. Do not skip an earlier eligible file to follow a Map priority.
3. Determine applicable SEC-001–SEC-074 checks from the canonical rules and known file responsibilities. Uncertain applicability remains eligible. Select one coherent group, normally at most four related SEC IDs, **all owned by the same existing Finder Skill**. Do not invent roles, infer coverage from a filename or a search hit, or make adjacent checks eligible merely to meet COUNT.
4. In IncrementalScan perform bounded exact lookups of `TARGET-relative-path SEC-XXX` in reviewed-files.txt. Valid recorded pairs are complete and skipped **without any freshness, file, dependency, rule, Git or hash comparison**. In FullScan the history is already cleared; in stateless mode never consult it. Malformed or unavailable mandatory history means BLOCKED. Never edit history.
5. If an enumerated page has no eligible work but more paths can exist, return CONTINUE with its last *actually enumerated* path; Root resumes in a fresh Scheduler. If no more source paths are available, return EXHAUSTED **only** when the native enumeration really reached end of SCOPE AND `HAS_DEFERRED no` AND no current/uncompleted pairs remain. Otherwise return LIMIT with remaining work, or BLOCKED if required evidence/tools are unavailable. Unreadable/truncated enumeration is never EXHAUSTED.
6. Honor remaining Finder slots. If no slot is available, return LIMIT. A repeated unchanged assignment is not progress: Root must defer or stop a stalled pair under the existing finite budgets, not repeatedly spawn the same agents. Never turn such a pair into DONE_CHECKS.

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
LIMIT src/AuthService.cs SEC-006 remains unresolved; no further budget or progress
```

```text
BLOCKED cannot verify filename enumeration or required history
```

No JSON, arrays, source snippets, invented IDs or additional text. One NEXT per call. Paths remain TARGET-relative within SCOPE; CHECKS must be canonical and owned by ROLE. Scheduler never writes a receipt or certifies a partial check as complete.
