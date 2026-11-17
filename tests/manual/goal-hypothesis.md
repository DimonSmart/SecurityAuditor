# GOAL=hypothesis isolation — native Codex manual acceptance (NOT RUN)

Use an authorized **read-only external** ASP.NET Core target with `Program.cs` calling `AddControllers()` and `MapControllers()`, and a controller with two reachable endpoints: `GET /api/files/read` calling `File.ReadAllText(path)` and `DELETE /api/files/delete` calling `File.Delete(path)`. Use the real installed plugin, native generic subagents, actual returned handles and flat protocol records. Do not execute the target, fake role results or mark tests PASS from these instructions.

Run these two commands with the same target, scope and small-model/budget setup:

```text
$security-scanner MODE=full SCAN_MODE=FullScan GOAL=hypothesis HYPOTHESIS="GET endpoint reads a file at the user-provided path without directory containment" MAX_WAVES=8 MAX_INVESTIGATIONS=4
$security-scanner MODE=full SCAN_MODE=FullScan GOAL=hypothesis HYPOTHESIS="DELETE endpoint deletes a file at the user-provided path without directory containment" MAX_WAVES=8 MAX_INVESTIGATIONS=4
```

## Required observations

1. **Exact handoff:** Inspect Root → Scheduler → File Scanner assignment and File Scanner → Finder assignment. Scanner must receive `GOAL=hypothesis` plus unchanged `HYPOTHESIS` (and TYPE when given); Finder must receive `goal_mode=hypothesis` and unchanged `vulnerability_focus`. Investigator and Verifier, when spawned, receive the same bounded claim. No invented hypothesis_location.
2. **Read only:** In the GET-focused run, Finder may read the DELETE method as CONTEXT but must not emit independent delete FINDING/REVIEW; Scanner must not spawn a delete Investigator/Verifier or emit delete OUTCOME or `SURFACE ... verified`. Deletion spends no investigation slots. An unrelated DELETE Surface may remain Inventory-only; forwarding a hint is not evidence of review.
3. **Reverse isolation:** In the DELETE-focused run, the GET read flow must not produce its own FINDING/REVIEW/OUTCOME or investigator work.
4. **Two checks, one cause:** SEC-031 and SEC-032 may both be assigned to the focused input flow; multiple records for the same cause must be deduplicated. Match requested flow before candidate handoff, not just the SEC ID.
5. **Negative goal:** Without controller registration, only positive inspected route/caller evidence can refute the *requested* reachability hypothesis; an absent finding, partial inventory or incomplete source cannot produce refuted. No unrelated candidate can settle the goal.
6. **Missing focus:** When a focused File Scanner receives a missing or corrupted HYPOTHESIS/TYPE in its assignment, no Finder is spawned, the result is blocked and Root must not mark findings, Surface states or full-file progress; when `FOCUS` acknowledgment is missing/wrong under an otherwise focused run, Root rejects it. This is a manual delegated-protocol fault-injection check, not a fabricated audit result.
7. **No whole-SEC credit:** For both focused runs Scanner must emit `FOCUS hypothesis` and only `CHECK ... PARTIAL` plus `LIMIT ... goal-limited`; an independently confirmed focused outcome may coexist. `reviewed-files.txt` remains empty after FullScan reset, even if FINDING history has terminal in-goal review entries. No full-SEC CONTINUE credit.
8. **Unfocused and count unchanged:** Compare an ordinary `MODE=full` and `GOAL=count COUNT=1` run on the same fixture. Neither gets FOCUS or vulnerability_focus; both remain eligible to investigate GET and DELETE until the first independent confirmation in the count run. No artificial type filter, no change to Finder or investigation budgets.
9. **Subtype filter:** For `GOAL=type TYPE="SQL Injection"` on an appropriate fixture, only that subtype is considered even within a broader canonical SEC group; expect `FOCUS type`, not broad SEC completion or a whole-SEC history receipt.
10. **Surface attribution:** A focused read investigation may promote the GET Surface only when a genuine Finder REVIEW + candidate-to-entry association and native Investigator/Verifier evidence exist. Unrelated surfaces must not be promoted by a context read or an out-of-scope finding.

Record the actual plugin version, TARGET/SCOPE, model, goal, child handles, FINDING/REVIEW and Scanner records, stop reason, budgets, available traces and history before/after. The plan is NOT a claim that native acceptance has run.
