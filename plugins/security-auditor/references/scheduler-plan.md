# One-file check plan

Scheduler returns one complete plan for exactly one eligible file. Root validates
it once and dispatches its GROUP rows in order. File Scanner still receives just
one small group and does not read the full plan. No persistent plan file, global
file × SEC queue, new agent role, source mutation tracking or dynamic replanning.

## Flat response

```text
PLAN
FILE src/Example.cs
POSITION 1
GROUP security-internal-injection SEC-014 SEC-018 SEC-020 SEC-021
GROUP security-internal-xss SEC-022 SEC-024 SEC-025
SKIP not_applicable SEC-051 SEC-052 SEC-053 SEC-054 SEC-055 SEC-056 SEC-057 SEC-058 | server-side file without mobile or WebView code
END
```

This abbreviated grammar example is not a valid complete plan: a real response
must account for **every SEC-001–SEC-074 exactly once**, across GROUP and SKIP.
POSITION is required only in priority order and is the selected queue row.
Return one FILE, at most 74 total GROUP/SKIP rows, and a final END. No ranges or
wildcards for SEC IDs. Each GROUP contains 1–4 IDs owned by its stated existing
Finder role. IDs must not repeat within or across any rows. GROUP row order is
execution order. SKIP rows may combine IDs sharing one reason and explanation.

Allowed SKIP reasons:

- `not_applicable`: a short concrete explanation establishes that this check
  does not apply to the file/technology/flow. No matching keyword, low score,
  uninspected source, missing context or lack of a finding is not such evidence.
  Include uncertain checks in a GROUP instead.
- `focus`: excluded by the exact GOAL=type|hypothesis restriction. Forbidden for
  GOAL=none|count. State the focus boundary briefly.
- `complete`: each exact file/SEC pair has an accessible Root-validated
  IncrementalScan receipt or accepted current-run COMPLETE evidence. Do not infer
  completion from Inventory, ranking, earlier positions or source freshness.

SKIP is an exclusion, not new audited coverage. Planning earns no receipts or
findings. Keep explanations short and free of source text or secret values.

## Root validation

Accept only the real assigned Scheduler result with correct native provenance,
FILE/SCOPE and POSITION. Check the complete canonical ID set, uniqueness, group
size, specialist ownership, focus restrictions and all `complete` evidence.
Require a stated valid reason for every SKIP; uncertainty must remain planned.
Root validates the contract and trusted references, not source vulnerability
proof. Do not silently drop bad rows, fill missing checks, or build a replacement
plan in Root. Reject the entire plan on malformed framing, missing/duplicate IDs,
invalid groups or unsupported skips. Allow at most one formatting-only correction
with the same Scheduler evidence under the shared retry rule. If still unusable,
mark that selected file unplanned/deferred and advance only an independently
validated file cursor to other available work. If the file/cursor itself cannot
be validated, use the normal queue fallback or bounded lexical failure policy.
Never restart the same rejected assignment indefinitely or claim it completed.

## Sequential execution

Retain only the current FILE, accepted POSITION or lexical path, ordered groups,
next group index and compact accepted completion/deferred/candidate references.
Dispatch one GROUP unchanged to one fresh File Scanner at a time, with remaining
budgets and exact focus. Do not pass SKIP rows or other groups to File Scanner.

After an accepted result, credit only its proven COMPLETE checks. Continue a
partially finished group in a fresh File Scanner with only its remaining SEC IDs
and validated continuation references; use the same specialist. Do not repeat
already COMPLETE checks. Progress continuations and the one no-progress retry
retain their existing limits. Once a group is complete or explicitly deferred,
advance to the next stored group **without calling Scheduler**. A local failure
must not discard later groups. GOAL-limited PARTIAL remains goal-limited, not a
reason to repeat a resolved focused assignment.

Only after all groups have been processed or explicitly deferred (including an
all-SKIP plan) advance QUEUE_AFTER to the accepted POSITION, or AFTER to FILE.
Release the plan and ask a fresh Scheduler for the next file with original SCOPE.
Keep HAS_DEFERRED yes while unresolved work remains. Reopening a deferred group
uses its original file/role/check assignment, not a newly generated plan.

A goal, user stop or exhausted resources may leave groups unstarted; report them
as unexamined, never complete. Preserve useful pending investigation/verification
when Finder credit is exhausted. An exhausted plan alone does not prove complete
file coverage. Overall scope_exhausted still requires a genuine final Scheduler
EXHAUSTED and no unresolved work. Reports identify Scheduler calls, accepted file
plans and completed/deferred/unstarted groups, separately from SEC coverage.
Count groups from the accepted GROUP rows only. SKIP rows, formatting corrections,
Scanner retries and continuations are not additional groups; report Scanner
invocations separately. Never advance the group index just because a child ended.
