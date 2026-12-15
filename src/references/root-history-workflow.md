# Root's optional V2 scan history

Load this reference only when `SCAN_MODE=FullScan` or `SCAN_MODE=IncrementalScan` is active. Otherwise the audit is stateless: do not read, create, reset or write history. Validate the mode and any explicit history path before delegation or file operations.

History is outside TARGET and the installed package, under a validated user-data directory keyed by the canonical absolute TARGET path. Two subdirectories of one repository have separate histories. Never select a parent-repository history when TARGET is nested. Never write into TARGET. Use native host file tools only.

FullScan clears the current V2 findings and Discovery review lists once at run start. IncrementalScan accepts only complete, valid V2 records. A reviewed-files receipt is one TARGET-relative path for a complete Universal Discovery primary review through physical EOF with every originating candidate terminal. It never means the file is safe.

Security Triage always reruns for every selected file, even during IncrementalScan. Do not store, load, or pass Triage Y/N rows between independent batches or between runs. N never earns a receipt, suppresses future Triage or becomes permanent coverage. An existing Discovery receipt cannot supply a Triage classification.

Findings history contains only a compact path, source location and canonical SEC identity for an accepted Investigator `not_issue` or independent Verifier `confirmed`/`false_positive`. A matching location and SEC identity alone do not prove that a later candidate is the same issue. Investigator/Verifier proof gates remain mandatory for new work.

If history is absent, malformed, inaccessible, unsafe or cannot be read back after writing, do not use it to skip work. Preserve accepted current-run results, continue scanning without unsafe reuse/persistence and report the limitation. Duplicate valid rows count once. Reports distinguish historical Discovery skips from Triage routing and work performed now. No history operation is a checkpoint or exact-resume guarantee.
