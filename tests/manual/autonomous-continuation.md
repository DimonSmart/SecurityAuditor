# Native regression: large-file continuation and fail-open routing

Use an inert authorized target with one source file larger than the local Discovery package budget, several small suspicious files and neutral controls. Ensure one file is exactly 16,385 UTF-8 bytes so it bypasses Triage. Run a read-only V2 audit with enough finite budget to exercise a continuation.

Verify that:

1. Triage receives complete files within its joint limits; a source file above the per-file cap goes directly to Discovery with no truncation.
2. Discovery splits large files into disjoint physical ranges, reports exact continuation coordinates, and a fresh child resumes only the pending range.
3. Missing, malformed, duplicated or ambiguous Triage output routes its affected file to Discovery as Y. No invalid response suppresses a file.
4. An N file remains available as context but is not reported as reviewed and does not create history.
5. Candidate work continues to Investigator and an independent Verifier while other useful Discovery work remains, subject to actual native slots and finite budgets.
6. Zero findings, partial inventory, local tool failure or one exhausted stage budget does not stop available work. Final output records the actual stop reason and leaves inaccessible/unexamined source visible.

Capture actual returned native handles and completed results. Hidden tool traces are an observation limit, not proof of success or an automatic BLOCKED status. Do not use benchmark expected labels in the prompt.
