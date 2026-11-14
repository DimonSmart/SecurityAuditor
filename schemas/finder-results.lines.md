# Finder — compact source-location protocol v2

Raw Finder-to-Root output is plain UTF-8 lines, not JSON, Markdown or code fences. Root already knows TASK_ID, role, assigned SCOPE and surface IDs. Models do not generate candidate IDs or quote source code.

One finding is **two lines**:

```text
FINDING SEC-031
src/Files.cs:42-48 | Untrusted filename appears to reach File.Delete
```

A different SEC ID on the same flow may be another FINDING block. At most 12 FINDING blocks. The second line MUST be `relative/path:line[-endLine] | brief concrete suspicion` (the ` | ` separator and nonempty comment are mandatory for FINDING). Describe the observed input, operation, or control and the specific reason this flow merits investigation; a generic SEC name or unsupported claim is insufficient. This is an unverified hypothesis, not proof. The shared location format remains unchanged for other roles. Coordinates must come from numbered source tool output, not invented or counted by the model. Do not emit duplicated finding blocks for the same flow and SEC ID.

A genuinely reviewed Root-assigned surface can be documented with a **two-line** receipt (at most 25):

```text
REVIEW S0001
src/FilesController.cs:20-27 | Inspected endpoint, authorization and input flow
```

A REVIEW means actual inspection of the assigned surface, not merely search, assignment or Inventory presence. Root validates S-ID, source range and concrete review evidence before raising coverage; an unsupported/empty comment is insufficient to demonstrate review.

Other allowed records:
- `LIMIT explanation` — unknown/unreadable/truncated/uninspected assigned file/line interval, missing adjacent caller/guard context, exhausted source-byte cap or candidate cap; can repeat. Root retains unfinished intervals.
- `NO_FINDINGS` — exactly when there are no FINDING records; never means secure.
- `DONE` — optional final line only when the complete *exact* assigned FILES or inclusive `path:first-last` RANGES were examined through numbered source tools. It covers **only this role's assigned portion**, never an unassigned suffix of the file or project. Do not emit when relevant work or limitations remain.
- `BLOCKED: explanation` — only when required skill/tools/delegation are unavailable and no successful output is possible.

Each fresh Finder receives an optional positive `MAX_MAP_SOURCE_BYTES` (default 8192) for cumulative TARGET source text across *all* tool responses, including repeated snippets, related config and source-bearing searches. This is not a token-context guarantee; follow `references/root-guardrails.md` to preflight reads and leave headroom. Load the complete assigned Skill/guardrails and only relevant SEC sections. If a neighboring caller or control is outside the assigned work or budget, report uncertainty with LIMIT, not safety. No response grammar change.

No headers, counters, searched arrays, booleans, JSON, source snippets or invented line numbers. A successful result contains at least a FINDING, REVIEW, LIMIT or NO_FINDINGS; if DONE is absent Root considers coverage incomplete. At the 12-finding cap, unfinished work must be LIMIT and no DONE. Allow one formatting-only retry using the same observed evidence. Root validates the mandatory FINDING comment against inspected code and passes the original suspicion to Investigator as an untrusted hypothesis alongside SEC ID and location. It must not fabricate a missing explanation or treat a generic label as evidence. Root independently checks locations and SEC ownership, never silently infers completion or a finding.
