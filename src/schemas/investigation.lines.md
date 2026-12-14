# Investigator — compact evidence text protocol v1

Return ONLY plain UTF-8 lines, not JSON, arrays, fences, candidate IDs or replicated source code. File Scanner owns the single assigned candidate, check ID and scope in MODE=full; Root alone owns persistent history.

Exactly one status line, then one WHY line:

STATUS needs_context
WHY An internal delete sink is visible, but neither the external caller nor attacker control of filename was established.
src/DeleteService.cs:20-23 | File deletion sink inspected
NEED src/DeleteController.cs

Allowed STATUS: `suspected`, `not_issue`, `needs_context`. `WHY` is one nonempty physical line describing the bounded trace, supported entry/input/sink/impact (or credential/library boundary), prerequisites, positive counterevidence and any material unknowns. No separate TRACE/REASON objects or repeated candidate ID. Follow WHY with zero or more bare `relative/path:line[-endLine] [| comment]` evidence lines (at most 12), then optional `NEED relative/path` lines (at most 8), for paths actually observed through source or tools. Do not invent filenames, calls, authority or code locations. Take numbers from numbered source tools.

`not_issue` requires POSITIVE inspected counterevidence explaining why the FULL candidate claim and every material supported path are excluded. It must cite at least one actual source location; a missing exploit proof or a blocked single route is insufficient. If a material alternative is unresolved, use `needs_context`. `suspected` requires source-backed supported entry and plausible unsafe flow and must cite evidence; a dangerous helper with unknown caller is `needs_context`. A confirmed vulnerability is never an Investigator outcome. Inability to inspect yields needs_context with a reason, not invented evidence.

File Scanner validates in MODE=full each location and known NEED path, keeps missing links unresolved, and independently applies its positive `not_issue` gate before history. No output may assert missing guards based on partial snippets. If a role/required tool is unavailable return only `BLOCKED: specific reason`.

In MODE=fast Root owns the one candidate and applies the same validation, evidence and status gates directly to the real native role result. No V1 Scanner receipt is required.
