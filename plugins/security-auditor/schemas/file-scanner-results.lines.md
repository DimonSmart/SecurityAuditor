# File Scanner → Root: flat text protocol v2

For `MODE=full`. The actual native parent knows TASK_ID, TARGET, SCOPE, PRIMARY_FILE, SEC IDs, role and allocated budgets. Emit UTF-8 text records, **never nested JSON, source snippets, code fences, repeated agent transcripts or generated candidate IDs**. All source references use verified TARGET-relative `path:line[-endLine]`. Root checks the returned native child identity, flat grammar, assignments, basic coordinate/scope bounds, budget accounting and status consistency, **not the underlying file evidence**.

Illustrative format (not an actual target result):

The FILE value must equal the assigned PRIMARY_FILE verbatim. Every primary
source anchor uses that same path. Do not prepend the working-directory,
repository or TARGET directory name, even if a tool displayed that prefix.

```text
FILE src/AuthService.cs
EOF 150
CHECK SEC-004 COMPLETE
CHECK SEC-006 PARTIAL
OUTCOME SEC-004 confirmed high src/AuthService.cs:42 | Request input at src/Api.cs:19 reaches token issuance at src/AuthService.cs:48; cross-tenant access
OUTCOME SEC-004 not_issue src/AuthService.cs:81 | src/Api.cs:92 enforces the sole supported route; all claimed bypasses excluded
OUTCOME SEC-006 needs_verification src/AuthService.cs:114 | Guard from src/Policy.cs:55 cannot be established for this caller
SURFACE S0001 verified src/Api.cs:19 | Finder REVIEW and confirmed candidate linked to this entry
CONTINUE SEC-006 src/AuthService.cs:101 | First unverified physical line after checked prefix
LIMIT SEC-006 unresolved authorization dependency
USED FINDERS 2
USED INVESTIGATIONS 2
END partial
```

For an explicitly focused GOAL, a normal terminal hypothesis may be confirmed even though all file/SEC checks remain partial:

```text
FILE UnsafeFileController.cs
EOF 23
FOCUS hypothesis
CHECK SEC-031 PARTIAL
OUTCOME SEC-031 confirmed high UnsafeFileController.cs:9 | GET request path reaches read sink without containment
LIMIT SEC-031 goal-limited: remaining SEC-031 flows outside this hypothesis not assessed
USED FINDERS 1
USED INVESTIGATIONS 1
END partial
```

This is a **format illustration**, not a claim that this specific file was audited.

## Mandatory envelope

- `FILE relative/path` is first and exactly the Scheduler-selected PRIMARY_FILE.
- `EOF n` follows FILE exactly once: the actual physical line count (nonnegative decimal) from the shared source-reading recipe, including empty and unterminated lines. Root independently checks this file metadata before accepting COMPLETE; an EOF conflict means affected PARTIAL/no receipt, not choosing the smaller number. A nonblank count cannot be used here.
- `FOCUS type|hypothesis` appears exactly once, immediately after EOF, **only** for focused GOAL. Root requires the matching acknowledgment and rejects missing/wrong FOCUS; nonfocused/count results must not include it. This is a task-restriction acknowledgment, not a copy of user text or source evidence.
- `CHECK SEC-XXX COMPLETE|PARTIAL` exactly once per assigned SEC, no extras. Under `GOAL=type|hypothesis`, all CHECKs are PARTIAL with a goal-limited LIMIT per SEC; a focused terminal candidate does not establish broad SEC coverage. Missing Finder DONE/ASSESSED in a focused run prevents range/SEC coverage, **not** a valid source-backed candidate OUTCOME or independently supported SURFACE stage. In comprehensive `GOAL=none|count`, missing DONE/ASSESSED still forbids COMPLETE and the receipt. Under `GOAL=none|count` existing COMPLETE gates apply. COMPLETE iff the entire file, every required source slice, concrete ASSESSED, necessary controls and all associated candidate gates have been validated from actual native child results under their returned handles. It does **not** mean safe. Accepted per-SEC intervals must cover physical1..EOF contiguously, including blanks. Missing or inconsistent result, unread source suffix, context or unresolved candidate forbids COMPLETE.
- `USED FINDERS n` and `USED INVESTIGATIONS n` occur once each, before END. Count **native child launch attempts** (Investigator count excludes Verifiers), including attempts whose spawn/result fails, within Root's remaining slots, max two Finders and three Investigators per task. Root validates the actual File Scanner counters against allocated slots and statuses, and may corroborate native child counts when exposed. Lack of internal child traces alone does not invalidate consistent usage.
- `END complete|partial|limit|blocked|goal_reached` exactly once, last. A focused Finder's omission of DONE/ASSESSED is **not alone** cause for END blocked when valid source-backed FINDING/REVIEW and native candidate evidence are available; report supported focused OUTCOMEs with CHECK PARTIAL and goal-limited LIMIT. Actual malformed source evidence, invalid native provenance or unresolved material links still fail their gates. Normal focused `GOAL=type|hypothesis` ends `partial` with focused OUTCOMEs (or limit/blocked for true failures), never `goal_reached` (reserved for count threshold). Nonfocused/count END semantics remain unchanged. complete iff all CHECKs COMPLETE; partial requires PARTIAL and explanation; limit requires LIMIT; blocked marks required native tool/result/Skill/provenance unavailable and affected CHECKs PARTIAL; goal_reached requires actual independent confirmation meeting supplied STOP_AFTER_CONFIRMED, potentially leaving other CHECKs PARTIAL.

## Source-anchored records

- `OUTCOME SEC-XXX confirmed critical|high|medium|low path:line | cause, entry/input/sink/impact and decisive numbered source references`: only after an independent Verifier's supported confirmation. In focused mode all OUTCOMEs must relate to the **exact requested TYPE/HYPOTHESIS**, not another operation covered by the same SEC. At most 12.
- `OUTCOME SEC-XXX not_issue|false_positive path:line | positive source-backed full-claim counterevidence`: terminal negative candidate outcomes. A partially disproved not_issue becomes needs_context.
- `OUTCOME SEC-XXX needs_context|needs_verification path:line | precise unresolved material link`: prevents COMPLETE for that SEC. For a source-backed candidate that is unfinished only because its next role/budget is unavailable, `needs_verification` starts the explanation with `stage=finder_candidate;` or `stage=investigator_suspected;` according to the highest accepted stage. This compact marker may be passed back only within the same run and never creates coverage/history by itself. These outcomes cannot create finding history.
- Every OUTCOME starts with a canonical **finding-history** `path:line`: real inspected declaration line of its enclosing method when known; otherwise verified source anchor, never model-counted. The description contains short decisive evidence coordinates and differentiating root cause. Same method/SEC key can describe multiple distinct flows; never deduplicate by that key alone. Outcomes may be reported even when CHECK remains PARTIAL.
- `SURFACE Snnnn reviewed|investigated|verified path:line[-endLine] | concise evidence link` is required **when a caller-supplied, validated S-ID has actually earned that stage and a record slot is available**, at most 12 records. Report only the **highest supported stage per S-ID in this result**, not repeated status updates. `reviewed` requires an actual accepted two-line Finder REVIEW for that exact entry; `investigated` additionally requires a source-backed candidate traced to that entry and an accepted actual Investigator result; `verified` additionally requires a corresponding independent Verifier's accepted source-backed result. The receipt's anchor identifies the inspected entry, and the short explanation must cite the specific reviewed flow/candidate association; a shared file, SEC ID, sink, helper or nearby line is insufficient. Multiple entries on one line require explicit route/symbol disambiguation. No SURFACE for merely forwarded hints, contextual reads, ambiguous links or fabricated S-IDs. An unattached confirmed OUTCOME remains valid; Root reports unattributed candidate work instead of promoting a guessed S-ID. If the 12-record cap leaves verified links unreported, credit only the emitted valid records and disclose the attribution-cap limitation; do not mislabel the underlying SEC CHECK or OUTCOME as PARTIAL solely because a Surface record did not fit.
- `CONTINUE SEC-XXX PRIMARY_FILE:line | first unverified physical line` optionally once per PARTIAL SEC, only after a **contiguous ASSESSED prefix validated from accepted native results** for that check in this run. Not a persistent checkpoint and not proof of the remainder. No CONTINUE for COMPLETE or for a gap.
- `LIMIT SEC-XXX reason` required for each PARTIAL (max two per SEC), naming an unexamined range, inaccessible evidence, unresolved candidate, local source-operation limit, missing native result, task budget or focused-goal exclusion of unrelated rule flows. A goal-limited LIMIT coexists with a terminal outcome for the bounded claim. If candidate count or output cap is reached, leave affected SEC PARTIAL; do not silently drop results.

Maximum 4 CHECK, 12 OUTCOME, 12 SURFACE, 4 CONTINUE and 8 LIMIT records per response. No other records; one formatting-only retry from the same observed evidence is permitted. An invalid record never earns credit; independently parseable valid records may be retained only when native provenance, assignment and meaning remain unambiguous without the invalid part. If framing/provenance is ambiguous, reject the affected result. Invalid status, SEC/ROLE mismatch, EOF mismatch, outside-SCOPE evidence, declared local-limit breach, unexplained COMPLETE, missing or inconsistent native result or child failure **never** earns a saved receipt or confirmed count.
