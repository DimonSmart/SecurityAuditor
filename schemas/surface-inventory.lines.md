# SecurityAuditor Surface Inventory — compact TSV protocol v5

Authoritative Inventory-to-Inventory-Coordinator contract (v5 records unchanged). Inventory is a read-only LLM investigator of external entry points and trust boundaries; this protocol does NOT replace semantic source analysis with code. Output ONLY UTF-8 TAB-separated records, no JSON, Markdown, fences, headers, IDs/counters, arrays, code quotes or secret values. All locations use TARGET-relative `path:line[-endLine]` obtained from numbered source tools (`references/source-locations.md`). No model-counted lines.

## Records

- `F<TAB>path` — begin ONE Coordinator-assigned file, in assigned order.
- `E<TAB>location<TAB>kind<TAB>entry<TAB>control` — a demonstrated externally triggered entry point.
- `B<TAB>location<TAB>kind<TAB>source -> target | expected safeguard<TAB>control[<TAB>FOR=entry_location]` — a potential lower-to-higher trust boundary.
- `L<TAB>reason` — this file was inaccessible, truncated or not fully inspected.
- `END` — the *whole* current file was examined; zero E/B is valid. Never combine END with L for the same file.
- `MORE<TAB>path:line` — the current file remains unfinished; `line` is the last **fully inspected physical source line** from numbered tool output, even if no E/B declaration appeared. It must advance beyond Coordinator's prior cursor; an initial cursor of 0 is not valid MORE output. MORE must be the very last record of the batch.

`<TAB>` denotes one literal ASCII TAB (U+0009); no tabs or newlines inside fields. Neither E nor B has a model-generated ID. The Inventory Coordinator assigns S0001/B0001 and maintains all coverage and deduplication. A child receives one primary file or its range and returns exactly one F block ending in END or MORE (or an incomplete L result); do not combine several files. If required tools, delegation or instructions are unavailable return ONLY `BLOCKED: specific reason` (no successful batch).

## E: five fields

1. `location`: exact source-tool-numbered declaration location, in current F file.
2. `kind`: `http middleware signalr grpc websocket graphql queue webhook file cli library event background other`. Ordinary inspected files/internal helpers are NOT entries. `file` requires demonstrated externally triggered processing.
3. `entry`: ONE short human-readable descriptor including source-backed **symbol and operation**, plus HTTP **method and route** when observed; otherwise `?` for unavailable details. Example: `GET /api/buildings | GetBuildings | read`. Do not invent registered routes, authentication, or public callers; non-HTTP entries use a meaningful external trigger and symbol.
4. `control`: `observed | concrete check`, `unknown | concrete unresolved guard`, `requires_review | conflicting/incomplete checks`, or `not_applicable | concrete reason`. `observed` means code was seen, NOT proven secure; missing local [Authorize] is not anonymous access. Include a short guard/policy location as part of the text if already known, without copying source.

## B: five fields, plus optional link

1. `location`: actual boundary source location in the current F file, not an invented declaration.
2. `kind`: short type, e.g. `object_access`, `upload_filesystem`, `ssrf`, `command_execution`, `auth_boundary`.
3. `source -> target | expected safeguard`: explicitly name the lower-trust actor/input, protected object/system and the expected control. Example: `request tenantId -> tenant buildings | object ownership check`. Never imply a missing guard from an unknown implementation.
4. `control`: the same four status prefixes as E, with concrete observed check or unknown.
5. Optional `FOR=path:line[-endLine]` points to an E location emitted in the SAME batch. Use it only when the exact location identifies ONE E; if two E records share that coordinate (even with different routes/descriptors), omit FOR because the reference cannot distinguish them. This replaces local B1/B2 IDs and E-side `b=B1` tags. The Inventory Coordinator checks ALL matching E records in the batch and merged run ledger, never silently choosing the first, last or all matches. If ambiguous, the Coordinator keeps B unlinked and records the unresolved association; shared coordinates do not distinguish the entries even after a reread. Unlinked B remains eligible for Finder navigation. Never infer a link just from proximity or a shared SEC ID.

## Example (literal TAB separators)

~~~text
F	backend/Endpoints/GetBuildingsEndpoint.cs
E	backend/Endpoints/GetBuildingsEndpoint.cs:42	http	GET /api/buildings | GetBuildings | read	unknown | tenant guard in service not inspected
B	backend/Endpoints/GetBuildingsEndpoint.cs:45	object_access	request tenantId -> building records | ownership check	unknown | downstream service guard uninspected	FOR=backend/Endpoints/GetBuildingsEndpoint.cs:42
END
~~~

A separate fresh child on an unfinished large-file range may return `F<TAB>backend/LongFile.cs` followed by `MORE<TAB>backend/LongFile.cs:230`. It is not another F block in the example child above.

## Source fidelity, limits and coverage

- Each assignment contains exactly one explicit small file in FILES or one RANGES continuation with inclusive physical-line bounds and a verified prior cursor. A fresh child has a cumulative TARGET source-text cap `MAX_MAP_SOURCE_BYTES` (default 8192, explicit positive override), counting all tool-displayed source, including repeated lines and search matches; bytes are not a token guarantee, see `references/root-guardrails.md`. One child handles one primary file; fitting the source-byte budget does not lift record limits. One batch has at most 25 E, 25 B and approximately 12 KiB of UTF-8 response. Stop BEFORE losing an entry or boundary; use MORE. The 25-path/40-match/100-source-line tool caps are PER tool response, not a total scope budget. Continue paginated/bounded reads within the source budget; never use the first N files as complete scope.
- E/B locations must lie in their current F file, be real positive source lines, and appear in source-declaration order; equal start lines are allowed for independent observations. The Inventory Coordinator validates boundaries/source freshness. It preserves each E/B control-prefix in its registry, including unknown controls when there are no B records. Do not count lines manually.
- A MORE cursor must be for its current F file, a single positive **physical** source line strictly beyond the assigned continuation cursor and at or after all E/B ranges. It MAY advance without any E/B when contiguous source lines were examined. Inventory owns actual numbered reads and cumulative source-byte accounting. Coordinator accepts the actual native result under its returned handle and checks assigned contiguous ranges, metadata line bounds, cursor progression and reported limits; it does not require internal tool transcripts. `MORE 0` is invalid. If no line was fully inspected, leave the work pending with BLOCKED. Never repeat a cursor, skip source gaps or advance past an incomplete multiline declaration.
- L cannot be combined with END; use MORE (or BLOCKED when appropriate), leaving the file pending. END means all physical source lines through actual EOF were inspected, not merely the planned range, and not that all runtime registrations or safeguards are known. Record uncertainty about observed entries/boundaries in existing E/B fields; do not emit a standalone uncertainty record or invent an E/B for an unproven registration. The agent does not supply `coverage` arrays, run IDs, total counts or a safety conclusion.
- The Inventory Coordinator conservatively merges by verified kind + location + actual descriptor/source-target-safeguard. It assigns global IDs, maps only unambiguous source-backed FOR associations, and preserves conflicting control observations as requires_review. An ambiguous FOR leaves the B observation valid and unlinked, with the relationship unresolved; it does not by itself invalidate an otherwise fully inspected file's END. Unknowns remain unknown; missing observations do not prove safety. Malformed, out-of-scope or truncated records cannot close coverage; one formatting-only retry is allowed using SAME observed evidence. END alone is not sufficient if Root has evidence the file was not examined.

The workflow remains native Codex: Inventory → optional Map → Finder → Investigator → independent Verifier. GOAL=count is a stopping threshold only; no scanner code, fabricated declarations, unsafe execution, target modifications or weakened independent proof.
