# Root's optional scan history (MODE=full only)

Root loads this reference if and only if SCAN_MODE is FullScan or IncrementalScan. Otherwise the audit is stateless: do not read, create, reset or write history. Smoke and discovery do not use it. Validate SCAN_MODE and forbid FINDINGS_FILE/CHECKED_FILES_FILE without active MODE=full before spawning or writing.

## Location and initialization

Default `FINDINGS_FILE=~/.security-auditor/findings/<project-key>/findings.txt` and `CHECKED_FILES_FILE=~/.security-auditor/findings/<project-key>/reviewed-files.txt`; project-key is SHA-256 of canonical absolute TARGET repository root (workspace root when no Git). Validate paths outside read-only TARGET, plugin and cache; reject symlink escapes, traversal, directories-as-files, aliasing each other or OUTPUT, permission failures or invalid options. Use only host-native persistent file operations; no project-owned runtime.

- **FullScan** creates/truncates both histories exactly once at run start, before Inventory or other children; previous reviews cannot skip work.
- **IncrementalScan** requires existing readable valid findings.txt; missing/corrupt/unavailable required history is BLOCKED. Read reviewed-files.txt when present, otherwise treat its absence on upgrade as empty and create it via permitted native tools. Preserve previous entries. Duplicate valid rows count once without rewriting; malformed nonempty entries are BLOCKED.
- On any read, reset, append or readback error immediately stop with `stop_reason=blocked` and do not claim progress persisted.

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

Root accepts only `schemas/file-scanner-results.lines.md` from the **actual native File Scanner** that Root spawned for the Scheduler-selected file/SEC/ROLE. Check the returned native child handle/provenance, grammar, authorized path, canonical anchor format, assigned SEC IDs, status consistency, supplied global-budget use and actual returned result availability. Compare its EOF record with the physical count from references/source-reading.md before crediting COMPLETE; reject outside-SCOPE evidence and known limit breaches. A nonblank count or incomplete interval ledger cannot authorize a receipt. File Scanner already validates source-backed child results for assigned numbered ranges, concrete findings/counterevidence, real method line, Investigator `not_issue` gate and independent Verifier. Root must not reproduce its semantic/file-range review.

From an accepted OUTCOME, append immediately the canonical `path:line SEC-ID` finding key after a **terminal candidate review only**. A focused `GOAL=type|hypothesis` candidate may be terminal with native-proven FINDING/REVIEW and independent source-backed confirmation **even when Finder did not report DONE/ASSESSED**; this does not grant a whole-file/SEC reviewed-files receipt:

| File Scanner OUTCOME | Persist findings.txt? |
| --- | --- |
| confirmed (independent Verifier; supported severity) | yes |
| not_issue (positive whole-claim refutation) | yes |
| false_positive (positive Verifier counterevidence) | yes |
| needs_context or needs_verification | no |
| missing/malformed/blocked/unfinished candidate | no |

Do not reuse a stored finding key to skip a new source-backed flow without **affirmative evidence that it is the same issue**. A bare history row has no root-cause/flow description: if equality cannot be established from available current and prior short evidence, investigate it rather than skip. Root tracks only short run-level candidate identities, not transcripts. Never silently merge distinct flows sharing SEC or one enclosing method. A verified in-run repeat may be skipped but not counted to reach GOAL=count.

From an accepted `CHECK SEC-XXX COMPLETE` **only under GOAL=none|count**, append immediately one `PRIMARY_FILE SEC-XXX` reviewed-files receipt and verify readback. Under `GOAL=type|hypothesis`, acknowledge the focus and require per-SEC PARTIAL with goal-limited LIMIT; never write a whole-file/SEC receipt from a focused task even if the bounded claim is confirmed/refuted. An accepted terminal in-goal candidate may still create its own findings.txt key. COMPLETE attests that File Scanner accepted actual Finder results for every bounded primary-file range, check-specific ASSESSED, true EOF, material context and terminal candidate gates. Root checks the compact completion envelope and provenance, **not** individual Finder read intervals or substantive candidate source. `PARTIAL`, reported incomplete source inspection, missing ASSESSED, LIMIT, unresolved controls or candidate statuses cannot create a receipt. A confirmed flaw and COMPLETE are compatible; a receipt is not a safety claim. Neither File Scanner nor any specialist reads or mutates history.

IncrementalScan Scheduler trusts every valid completed `file SEC` pair in reviewed-files.txt, skipping exactly those checks without source, dependency, Git or configuration freshness testing. The user is responsible for choosing suitable history. FullScan clears both files once; stateless audits never touch them. Candidate-review history and file-SEC history serve **different** purposes. Do not add persistent range/task checkpoints, hashes, diffs, snapshot state or a database.

## Counts

For GOAL=count COUNT=N count only new **distinct** independently confirmed root causes in this run, beginning at zero even when IncrementalScan history has old findings. Historical completed-file skips, Finder candidates, not_issue, false_positive, repeated confirmation and unverified statuses never count. Maintain `previous_findings` (zero after FullScan reset), `known_candidates_skipped`, `new_reviewed_findings`, `new_confirmed`, `new_false_positives`, `new_not_issues`, `history_total` and separate `checked_file_receipts_added` and `historical_file_checks_reused`. Distinguish persisted from merely observed progress. Missing append readback means BLOCKED.
