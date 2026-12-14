# Root's optional V1 scan history (MODE=full)

For MODE=fast use `references/fast-candidates-history.md` exclusively for file names, receipt formats and gates. Only shared external location validation, opt-in and readback/failure policies below are reused. Do not initialize V1 paths in fast.

Root loads this reference if and only if SCAN_MODE is FullScan or IncrementalScan. Otherwise the audit is stateless: do not read, create, reset or write history. Smoke and discovery do not use it. Validate SCAN_MODE and forbid FINDINGS_FILE/CHECKED_FILES_FILE without active MODE=full before spawning or writing.

History is an optimization and persistence aid, **not a prerequisite for scanning**. A history failure must not discard already accepted audit results or stop otherwise available source work. Root reports persistence/reuse limitations explicitly and never claims a write succeeded without readback confirmation.

## Location and initialization

Default `FINDINGS_FILE=~/.security-auditor/findings/<project-key>/findings.txt` and `CHECKED_FILES_FILE=~/.security-auditor/findings/<project-key>/reviewed-files.txt`. Hash the canonical absolute path of the selected TARGET directory with SHA-256 for the project key. SCOPE does not change this key. Selecting the repository root preserves its existing key. For a nested TARGET never look up, reuse, migrate or reset the former shared parent-repository history. If the nested TARGET has no history of its own, apply the ordinary empty-history behavior. Validate paths outside read-only TARGET, plugin and cache; reject symlink escapes, traversal, directories-as-files, aliasing each other or OUTPUT, permission failures or invalid options. Use only host-native persistent file operations; no project-owned runtime.

- **FullScan** attempts to create/truncate both histories exactly once at run start, before Inventory or other children; previous reviews must not skip work. If reset cannot be confirmed, disable history writes/reuse for the rest of the run and continue the audit without using old rows.
- **IncrementalScan** may reuse history only when the relevant file is readable, syntactically valid and trusted under the rules below. `reviewed-files.txt` may be absent on upgrade and is then empty. If findings or reviewed history is malformed, unsafe or inaccessible, disable reuse of the affected history rather than guessing; checks that cannot be safely proven complete from valid history remain eligible for scanning.
- On any later append/readback error, keep accepted in-memory results, disable further writes to the affected history for this run, continue available audit work and report `history unavailable/not persisted`. Do not use damaged or unverified history to skip checks.

## Exact flat formats

Actual files contain only one key per line, no headings, status, severity or details.

```text
src/Auth.cs:42 SEC-006
src/FileService.cs:40 SEC-031
```

These are `findings.txt` keys. Canonical format: `relative/path:positive-line SEC-XXX`. Prefer the actual enclosing method declaration, otherwise observed start line, as **already validated by File Scanner**. Distinct findings in one method may share this key; a history match alone is never proof of the same vulnerability.

```text
src/Auth.cs SEC-004
src/FileService.cs SEC-031
```

These are `reviewed-files.txt` whole-file receipts: exactly `relative/path SEC-XXX`. Normalize slashes and leading ./, preserve case; reject absolute/escaping paths and malformed SEC. Compare exact keys only, no hashes, Git differences, timestamps, rule/dependency changes or fuzzy line matches.

## Accepting File Scanner outcomes

Root accepts only `schemas/file-scanner-results.lines.md` from the **actual native File Scanner** that Root spawned for the Scheduler-selected file/SEC/ROLE. Check the returned native child handle/provenance, grammar, authorized path, canonical anchor format, assigned SEC IDs, status consistency, supplied global-budget use and actual returned result availability. Compare its EOF record with the physical count from `references/source-reading.md` before crediting COMPLETE; reject outside-SCOPE evidence and known local-limit breaches. A nonblank count or incomplete interval ledger cannot authorize a receipt. File Scanner already validates source-backed child results for assigned numbered ranges, concrete findings/counterevidence, real method line, Investigator `not_issue` gate and independent Verifier. Root must not reproduce its semantic/file-range review.

From an accepted OUTCOME, append the canonical `path:line SEC-ID` finding key after a **terminal candidate review only** when finding history remains writable. A focused `GOAL=type|hypothesis` candidate may be terminal with native-proven FINDING/REVIEW and independent source-backed confirmation **even when Finder did not report DONE/ASSESSED**; this does not grant a whole-file/SEC reviewed-files receipt:

| File Scanner OUTCOME | Persist findings.txt when history is available? |
| --- | --- |
| confirmed (independent Verifier; supported severity) | yes |
| not_issue (positive whole-claim refutation) | yes |
| false_positive (positive Verifier counterevidence) | yes |
| needs_context or needs_verification | no |
| missing/malformed/blocked/unfinished candidate | no |

Do not reuse a stored finding key to skip a new source-backed flow without **affirmative evidence that it is the same issue**. A bare history row has no root-cause/flow description: if equality cannot be established from available current and prior short evidence, investigate it rather than skip. Root tracks only short run-level candidate identities, not transcripts. Never silently merge distinct flows sharing SEC or one enclosing method. A verified in-run repeat may be skipped but not counted to reach GOAL=count.

From an accepted `CHECK SEC-XXX COMPLETE` **only under GOAL=none|count**, append `PRIMARY_FILE SEC-XXX` and verify readback when reviewed-files history is writable. If the append/readback fails, retain the accepted COMPLETE in current-run state, disable further persistence, and continue; do not claim that receipt was saved. Under `GOAL=type|hypothesis`, acknowledge the focus and require per-SEC PARTIAL with goal-limited LIMIT; never write a whole-file/SEC receipt from a focused task even if the bounded claim is confirmed/refuted.

IncrementalScan Scheduler may skip only exact `file SEC` pairs from a history file Root has validated for this run. If that history becomes unavailable or untrustworthy, stop using it and treat affected pairs as unreviewed. Valid historical pairs are reused without freshness checks; the user remains responsible for choosing IncrementalScan. Candidate-review history and file-SEC history serve **different** purposes. Do not add persistent range/task checkpoints, hashes, diffs, snapshot state or a database.

## Counts

For GOAL=count COUNT=N count only new **distinct** independently confirmed root causes in this run, beginning at zero even when IncrementalScan history has old findings. Historical completed-file skips, Finder candidates, not_issue, false_positive, repeated confirmation and unverified statuses never count. Maintain `previous_findings`, `known_candidates_skipped`, `new_reviewed_findings`, `new_confirmed`, `new_false_positives`, `new_not_issues`, `history_total` when known, and separate `checked_file_receipts_added` and `historical_file_checks_reused`. Distinguish persisted from merely observed progress. If history becomes unavailable, report the counts that remain trustworthy and label unknown/unpersisted values rather than inventing totals.
