# Verifier — compact evidence text protocol v1

Return ONLY plain UTF-8 lines, never JSON, arrays, code quotes, fences or candidate IDs. File Scanner owns the assigned candidate in MODE=full.

Examples:

STATUS confirmed
SEVERITY high
WHY An authenticated caller can choose the file path, which reaches deletion without a boundary check; this permits deletion outside the permitted directory.
src/DeleteController.cs:22-27 | Request-controlled filename
src/FileService.cs:42-48 | File.Delete sink

STATUS needs_verification
WHY No external caller, user input provenance or delete operation was established for this helper.
src/PathHelper.cs:29-36 | Only path normalization is visible

Allowed STATUS: `confirmed`, `false_positive`, `needs_verification`. A `WHY` line is mandatory and describes supported reachability/input/guards/sink/impact (or library/credential authority), counterevidence and unresolved assumptions. After WHY, use zero or more bare `relative/path:line[-endLine] [| comment]` evidence lines (max 12). Numbers must come from numbered tools; never count or guess. No other metadata.

`SEVERITY critical|high|medium|low` is REQUIRED **only** for `confirmed`, directly after STATUS; it is FORBIDDEN for false_positive/needs_verification (Root treats their severity as none). `confirmed` requires at least one actual inspected source location supporting the full reachable entry-to-impact chain and realistic prerequisites (or public-library / credential boundary), not a theoretical danger. `false_positive` requires at least one inspected location giving affirmative counterevidence against the candidate. `needs_verification` is mandatory when a material link is missing; it can have no locations if none are accessible. Never claim a dangerous helper is exploitable from its name alone.

File Scanner independently in MODE=full validates source locations and semantic evidence. Matching a numbered line is not proof of a vulnerability. No severity is assigned without an independently supported confirmation. If instructions or required tools are unavailable, return only `BLOCKED: specific reason`.

In MODE=fast Root owns the one candidate and applies the same validation, evidence and status gates directly to the real native role result. No V1 Scanner receipt is required.
