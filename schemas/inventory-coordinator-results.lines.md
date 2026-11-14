# Inventory Coordinator → Root: flat summary protocol v1

For `MODE=full` and optional `MODE=discovery`. A fresh Inventory Coordinator delegates at most TWO fresh Inventory workers and validates their native numbered source-read traces, their complete `schemas/surface-inventory.lines.md` v5 outputs, true EOF and progress. Root sees this **bounded summary**, never raw Inventory transcripts. No JSON, fences, source dumps or unverified claims.

Root supplies TARGET, SCOPE, TASK_ID, `BATCH_SLOTS` (1–2, never beyond remaining `MAX_INVENTORY_BATCHES`), `NEXT_S`, `NEXT_B` (positive next sequential run-global numeric IDs), `MAX_MAP_SOURCE_BYTES`, and at most ONE cursor: `AFTER path` or `MORE path:line`. First invocation has no cursor. Every invocation uses a fresh native context; no durable checkpoint/queue. The output is plain UTF-8 **one record per line**, with TAB-separated E/B fields and single-space-separated scalar headers/cursors.

Example (illustrative, not source evidence):

```text
STATUS partial
USED 2
ENTRIES 2
HTTP 1
BOUNDARIES 1
UNKNOWN_CONTROLS 2
E	S0001	src/Api.cs:42	http	GET /orders | GetOrders | read	unknown | policy outside inspected scope
E	S0002	src/Worker.cs:18	queue	registered order event handler	observed | authentication at src/Worker.cs:12
B	B0001	src/Api.cs:45	object_access	request orderId -> tenant records | ownership check	unknown | service guard unresolved	FOR=S0001
AFTER src/Worker.cs
END partial
```

## Mandatory envelope

- First record: `STATUS complete|partial|blocked`. In E/B definitions, `<TAB>` denotes a literal ASCII U+0009 TAB, not the text “<TAB>”. Last: `END complete|partial|blocked`; both statuses MUST agree.
- Exactly once each before E/B: `USED n`, `ENTRIES n`, `HTTP n`, `BOUNDARIES n`, `UNKNOWN_CONTROLS n`. Non-negative decimal integers, `USED` ≤ supplied `BATCH_SLOTS` ≤ 2; counts are based on **accepted** source-proven records only; `USED` counts all real Inventory worker spawns, even failed ones. Root corroborates actual native child count where visible.
- `E<TAB>Snnnn<TAB>path:line[-endLine]<TAB>kind<TAB>descriptor<TAB>control-prefix | concrete control note` (exactly six TSV fields) once per distinct verified Inventory E. Sequential numeric IDs (minimum four digits, more when needed) start at `NEXT_S`, increasing without gaps, exactly `ENTRIES` lines. `HTTP` equals the number with `kind=http`. `control-prefix` is `observed`, `unknown`, `requires_review` or `not_applicable`; the note is not a security verdict.
- `B<TAB>Bnnnn<TAB>path:line[-endLine]<TAB>kind<TAB>lower-trust source -> target | safeguard<TAB>control-prefix | concrete control note[<TAB>FOR=Snnnn]` (six or seven TSV fields) once per distinct accepted Inventory B. Sequential IDs (minimum four digits, more when needed) start at `NEXT_B`, exactly `BOUNDARIES` lines. A FOR link requires unambiguous source-backed association; two E records at the same line cannot be chosen by location alone. Unlinked boundaries are valid. `UNKNOWN_CONTROLS` counts E+B whose final control is `unknown` or `requires_review`, including unlinked B.
- At most 50 E, 50 B and about 16 KiB total per invocation (two leaf batches, each capped at 25 E and 25 B). Never truncate accepted observations silently. If an additional observation cannot fit, preserve that source position as pending with MORE instead of claiming coverage.
- Exactly ONE terminal progress record before END: `MORE path:line` (last fully and contiguously inspected physical line of an unfinished file), `AFTER path` (last fully completed source file, more paths not yet proved exhausted), `EOF` (verified end of SCOPE and all source inspection), or `LIMIT reason` (no safely advancing cursor). STATUS complete requires EOF; STATUS partial requires AFTER/MORE/LIMIT; STATUS blocked requires LIMIT. EOF is not inferred from a 25-path page or a small result.
- `AFTER` must be strictly later in lexical order than the supplied AFTER; `MORE` must advance beyond the supplied MORE in the same file, or follow a verified previously completed file. When continuing a MORE, return AFTER that same file only once it is genuinely fully inspected. An unstarted file remains pending; the returned cursor may never skip it. For zero readable source files, `USED 0` and EOF are allowed only after proven end-of-scope enumeration.
- A blocked response must still emit all five required scalar counters, with accepted-record counts zero when no source proof is available; `LIMIT reason` explains the blocker. If even the output contract cannot be loaded, a plain `BLOCKED: reason` is an error, never successful progress.
- An Inventory `L`, invalid MORE, premature END, lost source read/truncated native tool result, malformed/unverifiable record, or missing required role/protocol cannot be counted as completed work. At most one **formatting-only** retry using the same observed evidence is allowed; if no verified progress remains, return LIMIT and partial/blocked, not a fabricated continuation.
- Root validates native coordinator identity, assignment, exact IDs, counts, source-location syntax/SCOPE, cursor monotonicity, outcome consistency and budgets before accepting. Substantive E/B proof, slice continuity, actual source-byte totals, deduplication and E↔B association are **Coordinator responsibilities**. Native trace unavailable to Coordinator means blocked, never verified coverage.

Root may keep at most 256 compact S-ID/location and 256 B-ID/location entries in its run context. Excess source-proven E/B remain in the exact counters and are reported as **unindexed for attribution**, never treated as reviewed or verified without a later independently validated link. This index cap is not an Inventory batch/coverage cap. IncrementalScan history keys, Finder/Investigator/Verifier gates and TARGET read-only boundary are unchanged.
