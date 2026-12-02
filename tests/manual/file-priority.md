# Fixed file priority acceptance

Use the canonical dictionary and recipe from `src/`, then build and test each
installed package. Mechanical command checks verify ordering only. Native host
runs verify that Scheduler actually consumes the order and Root handles fallback.
Never treat ranking as source coverage or simulate an agent result.

## Mechanical recipe

Use a disposable source directory outside the plugin and a separate private
run directory. Execute the exact inline recipe from the installed reference.
Use inert text files; do not build or execute the sample.

- Put a no-signal file first lexically and a Process.Start file last. Require the
  latter first with score 10 and the zero-score file still present.
- Repeat Process.Start and its ProcessStartInfo alternative. Together they add
  10 once. Combine FromSqlRaw and SqlCommand and require 15. Equal scores use descending file-type priority, then
  stable C-locale path order, including spaces, quotes and Unicode names.
- Include hidden source, generated directories and symlink escapes. Search and
  enumeration share exclusions and SCOPE. Only permitted candidate paths appear.
  Test one-file, directory and multiple explicit roots plus an empty directory.
- Use more than 50 files. Pages have 25, 25 and the remaining number of rows.
  They cover the list exactly once. READY count equals the complete row count.
- Trigger an actual deadline with a shorter test-only timeout, a content read failure and an unsupported line-break pathname. Require a score failure to retain the validated zero-score base. An invalid pathname prevents base publication. No source snippets or matched values may reach logs or files.
- Verify missing commands take the documented fallback without installation,
  approval questions or repeated attempts. Validate malformed dictionary IDs,
  weights and expressions through the development package builder.

## Native Scheduler and Root

Run in both hosts where available, recording actual handles and results.

1. With ORDER content_priority and QUEUE_AFTER 0, Scheduler returns a high-score file
   even when its name is last lexically. NEXT carries its actual POSITION.
   Current-file groups finish before CONTINUE QUEUE_AFTER advances past it.
2. A later page includes zero-score candidates. The actual last position and
   no deferred work are required for EXHAUSTED. A short page before QUEUE_COUNT
   returns FALLBACK. Root never accepts that as scope completion.
3. Cause queue-read failure after a high-priority `z` file while an earlier
   lexical `a` file remains. Root first switches to file_type_priority without a cursor, then to filtered lexical on base failure. It
   retains accepted outcomes and pending work, and can schedule `a`. Repeated
   work consumes normal budgets. The priority pass is attempted only once.
4. Exercise stateless full, FullScan and IncrementalScan. Valid exact history
   pairs still skip checks without freshness tests. GOAL=count has identical
   ordering before early stop. GOAL=type/hypothesis retains its exact focus.
   Smoke and discovery create no priority artifacts or extra delegates.
5. Inventory/Map arriving later never changes queue positions. Temporary data
   is removed on normal completion, and inaccessible cleanup is reported.

## Reporting evidence

Record package revision, host, model, input scope, actual queue count/order,
Scheduler handles, NEXT/POSITION/CONTINUE/EXHAUSTED/FALLBACK results and whether
fallback continued. Mark unexecuted host cases explicitly. Compare elapsed time
to first Finder and final report on equivalent targets with equal budgets; an
ordering pass alone makes no claim of faster whole-project completion.

## Eligibility and autonomy regression

Run the development compatibility check after packaging. Its inert fixtures exercise the literal installed commands for classification, test overrides, path boundaries, ranking, paging, missing scoring tools, partial scores, loss of base and cleanup. On Windows use genuine Git Bash and record the rg version, drive-letter paths, Unicode and spaces. Record unavailable hosts explicitly.

In both native hosts run full and incremental with the same bounded scope. Include mixed tests and docs, a low-score clean file, a partially inventoried file and a local failed child. Force a scoring failure in the test host, observe zero content scores with intact base priorities, then remove access to the base and verify a filtered lexical restart. Compare validated source/check receipts and pending assignments across transitions. Stop only for an allowed reason. On Windows repeat the earlier premature-stop case with GOAL=count COUNT=1: zero findings, remaining credit and a verified Inventory cursor still require another useful task. Record native handles for that continuation and the eventual stop. A single independently verified finding consumes the count exactly once. Disclose all unexecuted cases.

## Observed development checks — 2026-12-01

Canonical changes based on main d55f27c, package version 0.14.2. The exact
documented recipe passed on macOS with rg 15.2 and jq 1.7 using disposable inert
text fixtures. Checked distinct signals and aliases, score ties, zero scores,
Unicode/quoted paths, hidden files, generated exclusions, symlinks, single and
multiple scope roots, empty scope, 67-file pagination, an actual shortened
test-only deadline, unreadable input and unsupported newline paths. Package
validation rejected duplicate IDs, invalid weights and invalid/empty-match
expressions. These are mechanical checks, not source-audit evidence.

Three fresh native Codex Scheduler children used gpt-6-luna with medium reasoning
and an isolated installed package. The two-file queue was `10<TAB>z.cs` followed
by `0<TAB>a.cs`.

- `/root/priority_scheduler` returned NEXT for z.cs with POSITION 1.
- `/root/priority_queue_failure` received an unavailable queue at cursor 1 and
  returned FALLBACK, without claiming EXHAUSTED.
- `/root/priority_lexical_fallback` received the documented restart assignment
  with ORDER lexical, original SCOPE and no CURRENT/AFTER. It returned NEXT for
  a.cs, demonstrating that the earlier lexical file remains reachable.

The restart handoff was supplied by the development test parent. This does not
establish automatic fallback by a full native Root run. Both host packages pass
static build validation; native Claude, the complete mode/history matrix and
end-to-end timing comparisons remain unexecuted.
