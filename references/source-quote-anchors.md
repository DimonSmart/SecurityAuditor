# Source quote anchors — all delegated roles

Every model-generated location is TARGET-relative FILE plus an exact, distinctive CODE/quote substring of ONE physical source line. No model-produced line numbers, grep prefixes, guessed code, ellipses, Markdown fences or secret literal values. Use a recognizable non-secret portion of a declaration when a source line contains a credential.

Root checks the path stays in the authorized TARGET/SCOPE, then reads the actual file and finds the quote as an exact substring. It must match exactly one physical line in the file; repeated matches on the same line count as one line. No fuzzy matching or whitespace normalization. On zero or multiple matching lines, Root requests at most one formatting-only retry with a longer quote from already inspected source, otherwise rejects that anchor. Never choose the first match arbitrarily.

Only Root computes the real positive 1-based line number, canonical method declaration line when actually evident, deduplication keys, coverage ledger, candidate and surface IDs, and unchanged history keys `file:line SEC-ID`. An invalid quote cannot establish a finding, completed review, continuation or history record.

Inventory E/B quotes are resolved in their current F file. MORE uses the unique quote of the last fully processed declaration, or 0 if no declaration was processed. Root checks cursor forward progress. Finder REVIEW receipts require both a valid quote and independent evidence of genuine assigned-surface review. Map, Investigator and Verifier quotes are untrusted and are checked against source before being promoted to evidence; an exact match alone never establishes exploitability.

Source lookup is mechanical validation only: no programmatic scanner or replacement for LLM security analysis.
