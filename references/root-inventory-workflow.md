# Root handoff to Inventory Coordinator (full; optional discovery)

Root owns scan MODE/GOAL, TARGET/SCOPE, finite **global** MAX_INVENTORY_BATCHES, MAX_MAP_SOURCE_BYTES, Scheduler/File Scanner dispatch, history and user reporting. **Root does not enumerate Inventory source files, select Inventory ranges, inspect Inventory agent traces or source, merge E/B, resolve FOR, assign S/B IDs or spawn Map.** The full lifecycle lives in `skills/security-internal-inventory-coordinator/SKILL.md`; its authoritative output is `schemas/inventory-coordinator-results.lines.md` (Inventory itself still uses unmodified v5 `schemas/surface-inventory.lines.md`).

**MODE=smoke** forbids coordinator and still launches exactly one direct Files Finder. **MODE=discovery** may optionally use Coordinator and optional Map; Finder remains direct (no File Scanner). **MODE=full** must create a genuine fresh generic `security-internal-inventory-coordinator` before Scheduler; the coordinator delegates fresh native Inventory children and optional Map. If mandatory spawn/Skill/result is unavailable, report BLOCKED. Accept partial verified Inventory without pretending completeness; bounded Scheduler scanning may continue if the remaining mandatory native runtime is available.

## One Root → Coordinator assignment

Send installed absolute ROLE_SKILL (loaded from actual installed path), validated TARGET and SCOPE, TASK_ID, **remaining inventory batch budget** and global used count (default total cap 8), per-new-child MAX_MAP_SOURCE_BYTES (default 8192), and any bounded, verified current-run continuation/page references. Do not pass source text, prior children transcripts or a project-wide list of filenames/SEC checks. Example grammar, with actual values provided only in a live task:

```text
ROLE security-internal-inventory-coordinator
ROLE_SKILL /installed/package/skills/security-internal-inventory-coordinator/SKILL.md
TARGET /authorized/project
SCOPE src
TASK_ID unique-native-task
MAX_INVENTORY_BATCHES_REMAINING 6
USED_BATCHES 2
MAX_MAP_SOURCE_BYTES 8192
```

Coordinator enumerates/partitions/validates in **bounded work slices**, normally ≤2 Inventory children per fresh Coordinator. When a continuation is necessary, Root starts a **new fresh** Coordinator with a verified lexical filename position, file/physical line cursor, cumulative counts/used credits, next IDs and accessible native registry page references. Use truly bounded state and page retrieval (max 25 S/B records per page), never full raw child answers. The global batch limit is **not** replenished on a new coordinator. Root may not assert continuity or complete based merely on quoted counters/cursors: require genuine previous provenance and accessible identity index. If no secure bounded continuation or page lookup exists, accept `STATUS partial` and `LIMIT registry inaccessible`, not a new empty registry, lost IDs or fictitious complete.

If the only LIMIT is the Coordinator's bounded work slice and remaining global Inventory credit plus exact compact continuation are available, continue through a fresh Coordinator **before Scheduler**. A work-slice boundary is not budget exhaustion. Stop Inventory at true enumeration/EOF completion, actual Inventory-budget exhaustion, or a specific inaccessible/invalid result or registry limitation. MAX_WAVES limits Finders, not Inventory. Retrieve compact index pages through their real Coordinator handles as needed; do not send raw Inventory responses or a complete registry to a new context.

## Accept the compact envelope, not source proofs

Only accept `schemas/inventory-coordinator-results.lines.md` from an actual matching child with native identity, installed ROLE_SKILL and authorized task. Check grammar, STATUS, cumulative USED_BATCHES and monotone distinct totals, SOURCE coordinate syntax/SCOPE for SURFACE/BOUNDARY/PRIORITY/PENDING, page limits and index identity uniqueness across inspected pages. Compact schema v2 SURFACE includes a mandatory control state; reconcile UNRESOLVED_CONTROLS against all distinct SURFACE and BOUNDARY records when the full index is present. Missing pages mean only a lower bound, never a guessed zero. The Coordinator alone validated the actual native child results for assigned source reads, true EOF, MORE progression, E/B/F/L/FOR semantics, dedup and Map. Root **must not** reread source or individual Inventory/Finder traces to second-guess it. Rejected/unverifiable data cannot create S IDs, increase counters or mean complete. Formatting-only retry once from unchanged evidence; no fresh discovery disguised as repair.

Root retains short validated S-ID → location/descriptor references or real native page handles for on-demand checks (including multiple S IDs on one line), not an unbounded E/B list. A File Scanner `SURFACE` must match an actual validated S ID from the relevant page and unambiguous attribution; unknown or inaccessible IDs remain unresolved, not promoted. Maintain each S ID's **exclusive highest proven** run-local state:
`inventory_only → assigned → reviewed → investigated → verified`.
`assigned` only for an actual scheduled corresponding surface, `reviewed` only on native-proven File Scanner REVIEW; `investigated`/`verified` only with Scanner-certified candidate association and Investigator/Verifier stages. Shared file/line/check does not prove attribution; a verified state does not mean a confirmed flaw. If a page cannot be consulted, do not guess a state.

Pass only grounded brief Coordinator Map PRIORITY lines to Scheduler as **nonexclusive** search hints. Scheduler still enumerates its own files and selects PRIMARY_FILE / SEC checks / Finder role; Root cannot use priority to exclude other files or change GOAL=count. Give File Scanner only matching short verified Surface/boundary/location hints for its selected file; full E/B lists are forbidden.

## Coverage reporting

For MODE=full report Inventory status complete/partial/blocked, actual used/max batches, distinct entries (HTTP separate), boundaries, unresolved controls and FOR links, known dynamic/guard unknowns, source-backed pending paths/ranges, enumeration continuation, limitations and state totals for inventory_only, assigned, reviewed, investigated, verified (reviewed_total is last three). A complete claim requires confirmed EOF of all authorized files **and** accounted registry/pages, not demonstrated protection of every endpoint. If not all pages or state deltas can be reconciled, state trustworthy lower bounds and the missing portion explicitly, not a synthetic total. Map absence/partial Inventory does not by itself prevent valid Scheduler/File Scanner work; SOURCE scan completeness is a separate claim. All history formats and SEC proof rules are unchanged.
