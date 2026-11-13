# Finder — compact source-location protocol v2

Raw Finder-to-Root output is plain UTF-8 lines, not JSON, Markdown or code fences. Root already knows TASK_ID, role, assigned SCOPE and surface IDs. Models do not generate candidate IDs or quote source code.

One finding is **two lines**:

```text
FINDING SEC-031
src/Files.cs:42-48 | Untrusted filename appears to reach File.Delete
```

A different SEC ID on the same flow may be another FINDING block. At most 12 FINDING blocks. The second line must be one valid `relative/path:line[-endLine] [| comment]` reference from `references/source-locations.md`; comment is optional but useful for understanding the suspicion. Coordinates must come from numbered source tool output, not invented or counted by the model. Do not emit duplicated finding blocks for the same flow and SEC ID.

A genuinely reviewed Root-assigned surface can be documented with a **two-line** receipt (at most 25):

```text
REVIEW S0001
src/FilesController.cs:20-27 | Inspected endpoint, authorization and input flow
```

A REVIEW means actual inspection of the assigned surface, not merely search, assignment or Inventory presence. Root validates S-ID, source range and concrete review evidence before raising coverage; an unsupported/empty comment is insufficient to demonstrate review.

Other allowed records:
- `LIMIT explanation` — unknown/unreadable/truncated/uninspected scope or candidate cap; can repeat.
- `NO_FINDINGS` — exactly when there are no FINDING records; never means secure.
- `DONE` — optional final line only when the complete assigned bounded scope really was inspected; not when relevant work or limitations remain.
- `BLOCKED: explanation` — only when required skill/tools/delegation are unavailable and no successful output is possible.

No headers, counters, searched arrays, booleans, JSON, source snippets or invented line numbers. A successful result contains at least a FINDING, REVIEW, LIMIT or NO_FINDINGS; if DONE is absent Root considers coverage incomplete. At the 12-finding cap, unfinished work must be LIMIT and no DONE. Allow one formatting-only retry using the same observed evidence. Root independently checks locations and SEC ownership, never silently infers completion or a finding.
