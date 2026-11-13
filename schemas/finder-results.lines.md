# Finder — compact source-quote protocol v1

Authoritative Finder-to-Root contract. Output plain UTF-8 lines, NOT JSON/NDJSON, Markdown, code fences, source line numbers, counters or candidate IDs. Root already knows TASK_ID, role, SCOPE and assigned surface IDs.

One candidate uses exactly four lines:

FINDING SEC-031
FILE src/Files.cs
WHY A user-supplied filename appears in a filesystem path.
CODE var path = Path.Combine(root, filename);

Repeat these four lines for other candidates, at most 12. Exactly one finding per distinct flow and SEC ID (two SEC IDs for one flow may be separate records). `CODE` must be a verbatim, nonempty, distinctive substring of ONE physical line in FILE. No source line numbers, `rg` prefixes, escapes, paraphrases, ellipses or credential literals. Root validates exact unique matches and derives actual line numbers. Quote a distinctive non-secret declaration prefix if a secret appears in the line. `WHY` identifies observed evidence and relevant unknowns, not a claim of confirmed exploitation.

A genuinely reviewed Root-assigned surface may optionally be documented with another four-line block (at most 25):

REVIEW S0001
FILE src/Controllers/FilesController.cs
WHY Inspected the endpoint and its related policy and data flow.
CODE public IActionResult Download(string filename)

`REVIEW` is evidence of actual review, never of a vulnerability. Do not emit for merely assigned, searched, inventory-listed or guessed surfaces. Root checks the S-ID and source-backed review independently.

Other one-line records:
- `LIMIT explanation`: explicit uninspected file/subtree, missing tool, unresolved caller/guard, truncated search or reached output cap. Repeat if necessary.
- `NO_FINDINGS`: only if there are zero FINDING blocks; this means no candidates found in inspected work, not safety.
- `DONE`: optional final line only after the ENTIRE assigned bounded scope was actually inspected, without relevant unknown/uninspected work. Never infer DONE from empty findings or a capped search.

A successful response contains at least FINDING, REVIEW, LIMIT or NO_FINDINGS. In the absence of DONE Root records partial scope; only Root may judge completion evidence. If 12 findings prevent further reporting, emit LIMIT, not DONE. All tag lines must be on one physical line and values nonempty; no unexplained lines. If the role cannot load instructions or use required tools return `BLOCKED: reason`.

Root validates `references/source-quote-anchors.md` before accepting evidence. One formatting-only retry is allowed, never new invented evidence.
