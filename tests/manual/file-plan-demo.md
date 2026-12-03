# Single-file plan: two-pass .NET demo

Create a separate disposable application with `dotnet new web`, outside the
scanner repository and package. Give it a small public endpoint that reflects
an HTML-encoded user parameter, plus another small endpoint so several SEC groups
apply. Build only as the development test operator, never from an audit agent.
Keep baseline source outside TARGET for comparison.

Build both scanner packages from canonical sources. Load the public audit Skill
from a separate built package; do not edit the package while a run is active.
Use real native agents, preferably the requested small model, with the same
MODE=full, one-file SCOPE, finite budgets and no scan history in both runs.
Use GOAL=none for the baseline to exercise the full plan. The changed-source run
may use GOAL=count COUNT=1 to verify independent detection and truthful early stop;
COUNT must not truncate the returned plan or change check selection. MODE=smoke cannot exercise Scheduler or File Scanner.

1. Run the baseline audit through the public Skill and record actual Scheduler
   and Scanner handles/results. Require one accepted PLAN with at least two
   groups, all 74 IDs classified exactly once, sequential unchanged dispatch and
   no intermediate Scheduler call. A final exhaustion call is distinct from
   another planning call. Do not equate no findings with comprehensive safety.
2. Only after the baseline and its children finish, the development operator
   removes HTML encoding in the demo endpoint. Keep a source diff. The scanner
   itself must never mutate TARGET. Build the deliberately vulnerable demo.
3. Run the stateless audit (optionally with the count stop above) without telling its agents the inserted defect
   or expected SEC. Require a source-backed finding with a real independent
   Investigator and Verifier, citing the input-to-HTML path. Record severity,
   proof/limitations and any duplicate reports of the same root cause.
4. Check the actual execution order against GROUP rows, per-group outcomes,
   remaining work and budgets. Confirm no Scheduler replan after each completed
   group, and no whole-file completion merely from an exhausted plan. Record
   stopped/deferred/unstarted work honestly.
5. Keep the final vulnerable demo separate and local. Save baseline/final source,
   exact request, observed handles, reports and a concise result outside TARGET.
   No scanner PR or publication is part of this test.

Native Root behavior and actual child results provide the acceptance evidence.
Static packaging checks and hand-written protocol examples alone do not pass it.

## Observed native run — 2026-12-01

A separate `dotnet new web` .NET 9 demo with a 26-line Program.cs was built before
both read-only audit runs. Fresh gpt-6-luna agents used medium reasoning. The
stateless baseline returned one accepted 11-GROUP plan (36 planned, 38 excluded
SEC IDs), processed all groups with 15 Scanner calls including retries,
continuation and one deferred-work reopen, and accepted 26 COMPLETE / 10 PARTIAL
checks. It was controller-stopped after the first pass, not reported exhausted.
The baseline XSS checks completed without findings while HTML encoding was used.

After the run and its children finished, the development operator replaced
`WebUtility.HtmlEncode(name)` with `name`. A fresh audit, given no defect/SEC hint,
used GOAL=count COUNT=1 and returned a full 7-GROUP plan (19 planned, 55 excluded
IDs). Root dispatched the first two groups sequentially without recalling
Scheduler. Actual Investigator `investigator_greet` returned suspected and an
independent `verifier_greet` returned confirmed/low for SEC-020 reflected HTML
injection. Root stopped at the goal and reported five groups unstarted. Source
snapshots confirmed that the audit agents did not modify the demo.

The trial exposed output-path ambiguity and budget-field/end-response mistakes;
canonical instructions were clarified and focused native control regressions
passed. Group counts were reconciled against actual PLAN rows, separately from
Scanner calls. The final package was used for the positive run. Baseline retained
missing coverage records, unavailable context and one rejected out-of-SCOPE
Investigator outcome. These are explicit limits, not a fully clean audit or proof
that every child obeyed SCOPE. Full history/focus/multi-file matrices and native
Claude execution remain unverified; no whole-audit speedup is claimed.
