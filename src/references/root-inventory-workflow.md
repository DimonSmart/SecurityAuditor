# Root handoff to Inventory Coordinator (full; optional discovery)

Root owns scan MODE/GOAL, TARGET/SCOPE, finite global `MAX_INVENTORY_BATCHES`, Scheduler/File Scanner dispatch, history and user reporting. **Root does not enumerate Inventory source files, select Inventory ranges, inspect Inventory agent traces or source, merge E/B, resolve FOR, assign S/B IDs or spawn Map.** The Inventory lifecycle lives in `skills/security-internal-inventory-coordinator/SKILL.md`; its authoritative output is `schemas/inventory-coordinator-results.lines.md`.

**MODE=smoke** forbids Coordinator and still launches exactly one direct Files Finder. **MODE=discovery** may optionally use Coordinator and optional Map; Finder remains direct. **MODE=full** attempts a genuine fresh generic `security-internal-inventory-coordinator` before Scheduler so Inventory/trust-boundary information can improve ordering. If the Inventory-specific Skill/schema/delegation is unavailable, record Inventory blocked and continue to Scheduler when its own installed resources/delegation remain usable. Inventory completion is **not** a prerequisite for source scanning: a partial result, exhausted Inventory budget, failed Inventory child, unavailable Map or failed Coordinator task leaves Inventory incomplete but Root continues through Scheduler/File Scanner whenever that path remains usable.

## One Root → Coordinator assignment

Send the resolved test selection and explicit scope roots. Whenever a validated base is available pass BASE_FILE and its eligible count, including after content scoring failure. Coordinator must enumerate that eligible set in lexical pages, independently of the Scheduler cursor. Otherwise apply the same policy with native filtered enumeration. Send installed absolute ROLE_SKILL, validated TARGET/SCOPE, TASK_ID, remaining global inventory credit (default total cap 100), previously established Inventory attempt count, numeric BATCH_SLOTS for this task, and any bounded verified current-run continuation/page references. Do not pass source text, prior child transcripts or a project-wide list of filenames/SEC checks.

```text
ROLE security-internal-inventory-coordinator
ROLE_SKILL /installed/package/skills/security-internal-inventory-coordinator/SKILL.md
TARGET /authorized/project
SCOPE src
TASK_ID unique-native-task
MAX_INVENTORY_BATCHES_REMAINING 96
USED_BATCHES 4
BATCH_SLOTS 2
```

Set BATCH_SLOTS to at most two and within the unspent global credit. Only these slots are allocated to this Coordinator. A registry page lookup uses zero Inventory slots. Each terminal source-reading child follows `references/source-reading.md`: ≤100 source lines/read, ≤40 search matches/call, ≤8 KiB source-bearing response and ≤10 source read/search calls total. A fresh continuation receives only verified cursor/state/page references, never prior Inventory answers, source or thought history. The global batch limit is not replenished by a fresh Coordinator.

When a Coordinator returns useful progress and a valid continuation, Root retains that continuation as available work while credit remains and resumes it before claiming no available work. Source scanning may interleave. It is not required to finish Inventory before Scheduler. Stop additional Inventory at true completion, Inventory-budget exhaustion, or a specific repeated/unchanged limitation, then continue other audit work.

Account for each task once.

- With a valid returned counter, charge returned USED_BATCHES minus incoming USED_BATCHES. Accept only a difference between zero and BATCH_SLOTS.
- If the Coordinator itself never started, charge zero Inventory attempts.
- If a launched Coordinator’s usage is unknown, charge its BATCH_SLOTS against remaining global credit. Keep USED_BATCHES at the last established count and report the uncertain charge separately.

## Accept the compact envelope, not source proofs

Only accept `schemas/inventory-coordinator-results.lines.md` from an actual matching child with native identity, installed ROLE_SKILL and authorized task. Check grammar, STATUS, cumulative USED_BATCHES and monotone distinct totals, SOURCE coordinate syntax/SCOPE for SURFACE/BOUNDARY/PRIORITY/PENDING, page limits and index identity uniqueness across inspected pages. Compact schema v2 SURFACE includes a mandatory control state; reconcile UNRESOLVED_CONTROLS against all distinct SURFACE and BOUNDARY records when the full index is present. Missing pages mean only a lower bound, never a guessed zero. The Coordinator alone validates actual native Inventory results, true EOF, MORE progression, E/B/F/L/FOR semantics, dedup and optional Map. Root **must not** reread Inventory source or individual Inventory traces to second-guess it.

A Coordinator `STATUS blocked|partial` is local to Inventory. Preserve every independently valid accepted page/count/priority, record pending/unverified Inventory areas, and continue Scheduler scanning if available. A formatting-only retry may repair the same evidence once; a no-progress Inventory task may be retried at most once when useful. Starting another fresh Coordinator does not reset that no-progress retry allowance. A continuation from a verified cursor is not a retry.

Root retains short validated S-ID → location/descriptor references or real native page handles for on-demand checks, not an unbounded E/B list. A File Scanner SURFACE must match an actual validated S ID from an accessible page and unambiguous attribution; unknown/inaccessible IDs remain unresolved, not promoted.

Pass grounded Map PRIORITY lines to Scheduler only as **nonexclusive** within-file check-order hints. Keep the fixed file queue unchanged. Scheduler still enumerates its own files and selects PRIMARY_FILE / SEC checks / Finder role. Missing/partial Map or Inventory never excludes a file or check. For each group dispatched from an accepted Scheduler PLAN, consult accessible Coordinator pages and pass a bounded set of relevant primary-file Surface IDs to File Scanner, at most 12 hints per invocation. Missing IDs/page access limits Surface attribution only; it does not prevent independent source scanning or valid findings.

## Coverage reporting

For MODE=full report Inventory status complete/partial/blocked, actual used/max batches, distinct entries (HTTP separate), boundaries, unresolved controls/FOR links, pending paths/ranges, enumeration continuation, limitations and trustworthy Surface state totals. Report **source scan completeness separately**: Inventory success is not a SEC review receipt, and Inventory failure is not proof that Scheduler/File Scanner work failed. If not all pages or state deltas can be reconciled, state lower bounds and missing attribution explicitly. Do not compute a synthetic coverage percentage when total inventory/scope is unknown.
