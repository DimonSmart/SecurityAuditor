# Inventory Coordinator → Root: compact line protocol v2

Only the **real native** `security-internal-inventory-coordinator` child emits these UTF-8 plain-text records. No JSON, Markdown fences, raw Inventory F/E/B observations, source snippets, delegated transcripts, unbounded file listings, or model-generated proof. Root checks native role identity, task/scope, allowed budgets, totals and page provenance; Coordinator owns native Inventory source evidence. Examples below are illustrative, not completed test results.

## Required envelope

```text
STATUS partial
USED_BATCHES 8
ENTRIES 137
HTTP_ENTRIES 112
BOUNDARIES 43
UNRESOLVED_CONTROLS 9
SURFACE S0001 src/Api.cs:20 | http | unknown | GET /items | List
SURFACE S0002 src/Api.cs:48 | http | observed | POST /items | Create
PRIORITY authentication src/Auth.cs:31 | unknown policy on public endpoint
PENDING src/LargeController.cs:201
ENUM_AFTER src/LastEnumerated.cs
LIMIT inventory budget exhausted
```

- `STATUS complete|partial|blocked`: exactly one, first. `complete` means all authorized source files actually read through verified physical EOF and all observations accepted/registered; not that every dynamic route or guard is known. `blocked` means required native delegation/evidence/Skill unavailable. `partial` includes budget, context, pagination or uncertain work.
- `USED_BATCHES n`: exactly once, **cumulative** established Inventory child launch attempts, including failed spawns. Add this task’s attempts to the incoming USED_BATCHES. The increase must be in 0..BATCH_SLOTS across the whole task, including page retrievals. Root accounts separately for any conservative charges from unavailable results. Integer 0..MAX_INVENTORY_BATCHES; full-mode default is 100 unless explicitly overridden.
- `ENTRIES n`, `HTTP_ENTRIES n`, `BOUNDARIES n`, `UNRESOLVED_CONTROLS n`: exactly once each, cumulative distinct **accepted** observations only. Non-negative; HTTP_ENTRIES ≤ ENTRIES, UNRESOLVED_CONTROLS ≤ ENTRIES + BOUNDARIES. UNRESOLVED_CONTROLS is exactly the distinct accepted E plus B whose control state is unknown or requires_review, counted after dedup; observed/not_applicable contribute zero. Zero boundaries does not imply zero unknown entries. Counts may be lower bounds only for partial/inaccessible registry state, explicitly explained by LIMIT, never silently reset to zero. No unverified records counted.
- `SURFACE Snnnn path:line[-endLine] | kind | control-prefix | short distinguishing entry`: optional 0–25 per page, **previously assigned** unique run-level S-ID, verified real coordinate, enough description to distinguish same-line endpoints. The mandatory control-prefix is exactly observed, unknown, requires_review or not_applicable; it is retained for count reconciliation and fresh continuations. It is a compact index, NOT original E. S IDs increase monotonically as new distinct entries are merged; no reuse/renumbering. Root uses only accepted index records for SURFACE attribution.
- `BOUNDARY Bnnnn path:line[-endLine] | kind | control-prefix | FOR=Snnnn|UNRESOLVED`: optional 0–25 per page of compact boundary references needed for aggregation/unknowns. No raw B fields; FOR only if unique and source-validated. Root does not need to adjudicate original FOR or source.
- `PRIORITY category path:line[-endLine] | short reason/unknown`: optional 0–6; only a verified native Map priority from `schemas/threat-model.lines.md`. No candidate/proof/SEC assignment/exclusion.
- `PENDING path:line`: optional bounded unfinished cursor, exactly the last **verified fully read** physical line (0 is permitted **only** for an unstarted file in this Coordinator→Root record); or `PENDING path` for an unstarted file. Never pass a false `END` or claim it is skipped. Up to 25 per message. If more pending items exist, give `ENUM_AFTER` instead of eliding them.
- `ENUM_AFTER path`: optional last **actually enumerated** file, the verified lexical continuation position; this does NOT claim directory enumeration finished. On unstarted scope use `ENUM_START` instead if needed.
- `LIMIT short reason`: required for partial/blocked, up to 6, including budget exhaustion, invalid END/MORE, unavailable native result or inaccessible registry. Exact remaining coverage is unknown when enumeration could not finish.
- `PAGE n`: optional positive index page ordinal (default first page). `NEXT_PAGE n`: optional next ordinal if a **real accessible run-local registry** has additional surface/boundary pages. Each page ≤25 SURFACE and ≤25 BOUNDARY; avoid delivering all pages to one context.
- `INDEX_REF native-child-handle`: optional only when the host exposes an actual Coordinator compact index page under its returned handle (task name or ID) for bounded later lookup; a raw Inventory child result is not an S-ID registry page. Never fabricate IDs, filesystem paths, stored results or assume an old child is accessible.
- `NEXT_S_ID n`, `NEXT_B_ID n`: optional positive next ordinal for a **verified** continuation, not a claim that an identity index exists. Root cannot use counters alone to authorize unknown S IDs or prove deduplication.

For SURFACE, parse only the fixed location/kind/control prefix separators; the rest is the distinguishing descriptor and may itself contain ` | ` (for example route | symbol). Do not reject that descriptor as an extra field. BOUNDARY control uses the same four states.

No other record types. Each numeric value is plain decimal. A formatting-only retry may repair the same verified facts once; it may not launch more Inventory or silently alter coverage.

## Safety, continuation and consistency

1. For a single current-run inventory, `USED_BATCHES` and accepted distinct totals are monotone; page retrieval must **not** increment them. Sum of visible page entries need not equal ENTRIES until all pages are retrieved, but every registered S ID must be retrievable from a real page and attributable to exactly one accepted identity.
2. Root may consult one page at a time and retain minimal validated ID/location indices or actual native reference IDs. It must reject SURFACE records from File Scanner whose S IDs have **not** been validated against the relevant page. Never infer a link from the same file, line, SEC or sink.
3. Fresh Coordinator continuation is allowed only with a verified `PENDING` cursor and/or `ENUM_AFTER`, already-used budget, next-ID positions, and access to enough genuine prior registry information to enforce duplicate/identity uniqueness. Do not paste old child transcripts or persist checkpoints. If the host cannot revisit referenced pages and bounded state is insufficient for exhaustive dedup/status accounting, return partial with `LIMIT registry inaccessible`; **never** claim complete.
4. When reporting `STATUS complete`, no pending or unresolved filename enumeration is allowed. Unknown dynamic routes/controls or an ambiguous B→E relationship can remain, and must be reported separately from inspected source coverage.
5. A reported invalid/incomplete source read or inconsistent native result, a repeated MORE, a premature END, a source child exceeding local read/search/response limits or missing/unverified observations cannot increase confirmed coverage or a cumulative count. Report limits and keep the region pending.
6. Root alone updates later Surface states: `inventory_only → assigned → reviewed → investigated → verified`, based on valid Scheduler/File Scanner attribution. Final state totals must be mutually exclusive; if the full S-ID registry or transitions cannot be accounted for, report lower bounds and missing attribution, not invented complete totals. Reconcile cumulative unknown/requires_review classifications against distinct SURFACE plus BOUNDARY records when all pages are available; a mismatch cannot be accepted as complete.

Enumeration exhaustion covers only eligible primaries under the assigned test selection. Context-only files and exclusions earn no source coverage.
