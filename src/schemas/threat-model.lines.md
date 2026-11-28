# Map — compact priority text protocol v1

Return ONLY plain UTF-8 lines. No JSON, Markdown fences, schema wrappers, candidate IDs, repeated TARGET/SCOPE, counters, code quotes or source excerpts.

One prioritized search hint is exactly two lines:

P network
src/App/Proxy.cs:20 | User URL reaches HttpClient; destination controls unknown

The first line uses `P <category>` where category is one of authentication, injection, xss, files, network, configuration, mobile, ai, privacy, resilience. The second line MUST be a valid `relative/path:line[-endLine] | why and important unknowns` from `references/source-locations.md`. Up to 6 P blocks, preferably 1–3, ordered by priority. The Inventory Coordinator knows assigned TARGET/SCOPE and validates source-anchored priorities before Root sees the compact hints. Scheduler alone chooses the actual PRIMARY_FILE, relevant SEC group and Finder ROLE; P only influences priority, never authorizes a scope expansion. Do not ask the model to repeat or invent a separate scope. Priorities only affect search order, never findings, exclusions or coverage.

If no grounded priority exists emit `NO_PRIORITIES` (only when there are no P blocks). Optional `LIMIT reason` lines (up to 6) record unavailable files, truncated paths, unsupported framework, uncertain entry/actor/guards or uninspected source. Zero priorities do not imply safety. All source line numbers must come from numbered tools; never count or guess. A priority cannot claim a control is missing or exploitable merely because it was not seen.

Successful output contains at least a P block or NO_PRIORITIES; LIMIT alone is not a success. If required role/tools are unavailable return only `BLOCKED: specific reason`. For malformed output, the Inventory Coordinator permits one formatting-only retry of the SAME evidence and otherwise falls back conservatively while reporting the mapping failure.
