# SecurityAuditor Surface Inventory — compact location-based line protocol v3

This file is the authoritative **agent-to-Root** contract. Inventory emits plain UTF-8 lines, NOT JSON/NDJSON, Markdown or a code fence. Root interprets and validates the lines, keeps pending work and coverage, merges entries, and assigns run-global IDs. This is a data protocol, not a scanner or replacement for LLM source analysis.

## Grammar

Fields are separated by one ASCII TAB (U+0009), not spaces. One physical line equals one record. Blank lines and other record types are invalid. All fields are single-line: collapse embedded TAB/CR/LF to ordinary spaces; never add field escaping or emit literal secret values; location fields use path:line[-endLine] with optional commentary. In descriptive fields, ordinary spaces, commas, slashes and equals signs are allowed. TARGET-relative paths use forward slashes, never absolute paths or `..` segments. No headers, timestamps, counters, JSON punctuation or separate wrapper.

- `F<TAB>path` — begin one assigned file. Exactly one file section per file in one batch, in assignment order.
- `E<TAB>location<TAB>kind<TAB>symbol<TAB>route<TAB>method<TAB>operation<TAB>auth-state[<TAB>key=value ...]` — observed externally reachable entry point in current file.
- `B<TAB>id<TAB>location<TAB>kind<TAB>source<TAB>target<TAB>expected-control<TAB>control-state[<TAB>key=value ...]` — observed potential lower-to-higher trust boundary in current file.
- `U<TAB>description` — unresolved relevant registration, route, framework or external-reachability question in current file; Root keeps inventory completion uncertain.
- `L<TAB>description` — source-access, inspection or coverage limitation in current file.
- `END` — the whole current file has actually been examined, even if it has zero E/B records; U still makes project-wide coverage potentially partial.
- `MORE<TAB>after_location` — current file is not fully examined; continue after a single-line location for the last fully processed declaration in the current file, or `0` if none was processed. This MUST be the final record of the batch.

All file sections start with F and end with exactly one END or MORE. A batch may omit trailing *unstarted* assigned files; Root retains them as pending. A successful batch must include at least one F section; an empty output is not evidence of inspection. At most one MORE is allowed, always last. A batch may contain no E/B records, but must never invent a file entry to fill space. `BLOCKED: <specific reason>` is the only non-protocol response when required tools, skill or permissions are unavailable, and indicates no successful batch.

## E fields

- `location`: a source-tool-numbered `relative/path:line[-endLine]` pointing to the inspected source declaration, not a copied code quote. Its path must match the current F path.
- `kind`: one of `http middleware signalr grpc websocket graphql queue webhook file cli library event background other`. `file` is only for an externally triggered file-processing **entry point**, not an ordinary inspected file.
- `symbol`, `route`, `method`: inspected source-backed value or `?` (unknown/not applicable); never synthesize routes. For non-HTTP records route and method are normally `?`.
- `operation`: `read create update delete admin execute unknown`.
- `auth-state`: `observed unknown not_applicable requires_review`. An observed policy is NOT a proof of effective security; a missing local attribute is NOT anonymous access.
- Optional, repeatable tagged fields: `in=...` (untrusted input), `ctl=...` (observed control with source context), `unk=...` (unknown guard/registration), `svc=...` (related service), `b=B1,B2` (references to batch-local boundary IDs). `b=` occurs at most once; B references MUST exist in this same batch. Other tags are forbidden.
- For `auth-state=observed`, at least one `ctl=` is required. For `auth-state=requires_review` or `unknown`, use `unk=` when there is a concrete unresolved guard/route to explain. Do not output empty tags.

## B fields

- `id`: batch-local `B1`, `B2` ...; unique within a batch. Root remaps these to run-global `B0001`...
- `location`: a source-tool-numbered `relative/path:line[-endLine]` for the observed boundary, matching the current F path.
- `kind`, `source`, `target`, `expected-control`: concise nonempty observations about less-trusted actor/input, protected resource, and expected guard.
- `control-state`: `observed unknown not_applicable requires_review`.
- Optional repeated fields: `ctl=...` (observed control), `unk=...` (unresolved control). At least one `ctl=` when state is observed. No separate repeated unknowns array. Never claim a vulnerability from missing evidence.

## Example

~~~text
F	backend/Endpoints/GetBuildingsEndpoint.cs
E	backend/Endpoints/GetBuildingsEndpoint.cs:42	http	GetBuildings	/api/buildings	GET	read	unknown	in=tenantId	unk=tenant guard unresolved	b=B1
B	B1	backend/Endpoints/GetBuildingsEndpoint.cs:45	object_access	request tenant	building records	tenant ownership	unknown	unk=service guard not inspected
END
F	pipeline/codex/root.md
END
F	backend/Endpoints/Users.cs
E	backend/Endpoints/Users.cs:80	http	GetUser	/api/users/{id}	GET	read	observed	ctl=RequireAuthorization on route group
MORE	backend/Endpoints/Users.cs:80
~~~

The example uses TAB separators and illustrative source-tool-provided locations. Root validates all numbered locations against authorized files.

## Caps and completion

- Each assignment: at most 25 specific TARGET-relative files or a verified continuation cursor. Each emitted batch: at most 25 E records, 25 B records and approximately 12 KiB text (if a cap is reached, stop before omitting the next required record and use MORE).
- Every completed file needs END; inspect the *whole assigned file*, not just the first tool response. Root alone tracks assigned/examined/unexamined paths by validated END/MORE and pending queue; the child never echoes assigned_paths, coverage arrays, counters, status flags, global IDs or JSON structures.
- For MORE, after_location is an actual single-line numbered source coordinate in the current F file; Root checks strict forward progress against the assigned cursor, accepts 0 only at the start, and rejects loops, fabricated/out-of-bounds ranges, gaps and lost boundary-dependent entries.
- A response that stops unexpectedly, violates record grammar, reports fake anchors or omits necessary continuation cannot establish complete coverage. Root may request a single **formatting-only** retry of the same observations, then reports partial/blocked instead of silently accepting.
- After validating locations, Root computes the existing deduplication keys `kind|file|line|symbol|route|method` for E and `kind|file|line|source|target|expected-control` for B; `?` normalizes to an empty key component. Preserve contradictory controls as requires_review. Root creates S0001... and B0001... IDs and counts; only validated source-backed observations are admitted.

Native Codex child delegation, untrusted source content, read-only TARGET, authorization checks, Finder evidence gates, GOAL=count stop-only semantics and persistent findings.txt history are unchanged.

See `references/source-locations.md` for the universal source-location syntax, numbered-tool guidance and Root validation. Do not copy code quotes or count line numbers manually.
