# File selection and priority acceptance

Use the canonical selection policy in `src/rules/file-eligibility.md` and the inline, metadata-only recipe in `src/references/file-priority.md`. These checks verify deterministic ordering and safe fallback only; ranking does not provide security coverage.

## Mechanical package checks

Build both packages and run `python3 tests/compatibility/file_selection.py`. The inert fixture exercises the exact installed commands for classification, test overrides, path boundaries, ranking, pagination, missing scoring tools, invalid partial scores, base fallback and cleanup. It verifies all eligible zero-score paths remain represented.

The recipe should keep duplicate signal matches from double-counting, combine independent signals, and break ties by file-type priority then stable C-locale path order. Include spaces, quotes, Unicode names, hidden files, generated exclusions, symlinks, single/multiple roots, an empty scope and more than 50 eligible files. Force a scoring timeout and content-read failure with a shorter test-only deadline; the validated base must remain usable. No source content or matched values may enter the metadata artifacts.

## Native V2 use

Run the same installed V2 package on an inert authorized target. Confirm the accepted deterministic order is stable through batching and Discovery, every eligible file remains represented, and failures fall back once without silently dropping paths. Record the actual target count, selected order or fallback, target scope, host/model, and unavailable metadata. Triage N is not coverage; only accepted Universal Discovery results can advance source review.
