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
   even when its name is last lexically. PLAN carries its actual POSITION.
   Root executes or defers the plan's groups before advancing QUEUE_AFTER itself, without another Scheduler call for that file.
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
Scheduler handles, PLAN/POSITION/CONTINUE/EXHAUSTED/FALLBACK results and whether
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

Before integration with the single-file PLAN protocol, three fresh native Codex Scheduler children used gpt-6-luna with medium reasoning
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

## Observed development checks — 2026-12-02

macOS, Codex native generic agents, gpt-6-luna with medium reasoning. Packages were built locally. The baseline was d0588d4, RadioManager was 81cc0992. No project build, execution, freshness check, or scan-time modification tracking was used.

| Matched RadioManager trial | Baseline | Updated |
| --- | ---: | ---: |
| Whole-target queue rows, default settings | 270 | 180 |
| Files under tests/ in that queue | 61 | 0 |
| Queue preparation, median of five alternating paired trials | 0.336 s | 0.547 s |
| Single-file smoke, seconds including host scheduling | 196 | 87 |
| Numbered primary read for that smoke | 52 lines / 3310 bytes | 52 lines / 3310 bytes |

The updated enumeration observed 272 distinct names, excluded 61 test files (five project manifests) and 31 other files. INCLUDE_TESTS=true yielded 241 rows. Queue preparation includes enumeration and scoring through successful publication. It conveys no source coverage. The updated recipe classified BOM-marked UTF-16 scripts as eligible and rejected a NUL-containing binary with a source filename in the mechanical fixture. Both packaged recipes passed on macOS, including paging, scope, fallback and cleanup. Two builds produced byte-identical archives for each host.

For the matched smoke, the terminal Finder's numbered-read command wrote an external metadata-only receipt. The observed 1..52 span of src/RadioManager.Web/StorageReadiness.cs and rendered size matched independent measurement. Hidden tool calls are unverified. The baseline Finder gave NO_FINDINGS and a context limit. The updated Finder raised an unverified SEC-035 hypothesis at lines 41–43, correctly leaving directory permissions and concurrent access unknown. The baseline waited for a host thread slot. Neither result included DONE or a whole-file SEC receipt. These timings do not establish end-to-end speedup.

A separate manifest-only trial used src/RadioManager.Web/RadioManager.Web.csproj (5 physical lines, 810 bytes). Its scoped SEC-029 review was partial: the manifest identifies references but contains no upload handler or upload limit. Out-of-scope handler behavior remained unknown. A staged scoring failure on an inert fixture retained the validated type-order queue; native source work continued after a local Inventory failure. One Finder mixed FINDING and NO_FINDINGS in the same response, contrary to its schema. Independent verification did not establish the deployment impact of the reported log flow. No confirmed RadioManager finding or whole-project source coverage resulted from these experiments.

The CI matrix is configured for Windows Git Bash, Linux and macOS. This development session executed the macOS matrix checks locally. Native Claude Code and Windows premature-stop behavior were not observed.

History regression used isolated files outside RadioManager. IncrementalScan validated the seeded manifest/SEC-029 pair. After a content-queue failure its fresh Scheduler on the type queue returned EXHAUSTED; it launched no source Scanner, and the historical row stayed intact. The timed interval included a host disconnect. A separate FullScan reset the same seeded pair in a different history file, verified readback of an empty file, and dispatched a fresh Scanner for that manifest and SEC-029. Inventory and source review were counted separately.

A separate generated 26-line positive control explicitly connected the email supplied to a POST handler to a log handler and a public log-reading route. In an ordinary count-limited full run the first check group produced no confirmed validation issue. A subsequent privacy Finder, Investigator and independent Verifier produced SEC-065 at medium severity. Static examination of lines 7–23 supports the reported flow. The Scanner returned END goal_reached and all four SEC checks PARTIAL. The finding is specific to the fixture and does not imply complete file coverage. This run used the package immediately before the UTF-16 metadata-only adjustment, on a UTF-8 fixture.

In a three-manifest focused SEC-029 run a blocked Inventory child yielded no Inventory source credit. Root continued to Cloud and Storage (nine lines each), then selected Web (five lines) for a third Scanner wave. A Scheduler proposed configuration SEC IDs outside the requested focus, and one Storage Scanner reported a missing TYPE before launching any Finder. Root rejected the first assignment and used bounded fresh retries. Both earlier manifests yielded PARTIAL and did not justify whole-file SEC receipts. Physical EOF and assigned ranges are not evidence that every hidden child read stayed within the per-call cap.
The third Scanner also returned SEC-029 PARTIAL (Web EOF 5, one Finder, zero investigations). The final Scheduler returned LIMIT for unresolved SEC-029 with no Finder budget. The harness ended observation without a final Root report. All three manifest assignments produced actual native Finder output. No handler or upload limit was established. The three manifests comprise 23 physical lines; only the separate 52-line C# smoke has comparable, independently measured read-size receipts before and after.

The positive control and the single-manifest FullScan produced their Scanner envelopes, but their Root agents did not return final reports during observation and the harness interrupted them. Their end-to-end duration is excluded. On the positive control the harness verified cleanup separately. The cleanup command succeeded on a known interrupted run as well. Findings and history effects above describe the observed stages only.
