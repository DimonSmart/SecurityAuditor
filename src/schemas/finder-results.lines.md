# Finder — compact source-location protocol v3

Raw Finder-to-parent output is plain UTF-8 lines, not JSON, Markdown or code fences. The caller (File Scanner in full, Root in smoke/discovery) already knows TASK_ID, role, assigned PRIMARY_FILE, exact primary FILES/RANGES, SCOPE and surface IDs. Models do not generate candidate IDs or quote source code.

Use the assigned `PRIMARY_FILE` spelling for locations in that file. For example, with TARGET `/repo/src/Worker` and PRIMARY_FILE `Runner.cs`, emit `Runner.cs:12`. Prefixing `src/Worker/` would identify a different path inside TARGET. Resolve every context coordinate from the same TARGET.

One finding is **two lines**:

```text
FINDING SEC-031
src/Files.cs:42-48 | Untrusted filename appears to reach File.Delete
```

A different SEC ID on the same flow may be another FINDING block. At most 12 FINDING blocks. The second line MUST be `relative/path:line[-endLine] | brief concrete suspicion` (the ` | ` separator and nonempty comment are mandatory for FINDING). Describe the observed input, operation, or control and the specific reason this flow merits investigation; a generic SEC name or unsupported claim is insufficient. This is an unverified hypothesis, not proof. The shared location format remains unchanged for other roles. Coordinates must come from numbered source tool output, not invented or counted by the model. Do not emit duplicated finding blocks for the same flow and SEC ID.

A genuinely reviewed caller-assigned surface can be documented with a **two-line** receipt (at most 25):

```text
REVIEW S0001
src/FilesController.cs:20-27 | Inspected endpoint, authorization and input flow
```

A REVIEW means actual inspection of the **caller-provided S-ID's specific entry/control/data flow**, not merely search, assignment or Inventory presence. When a supplied surface is actually inspected and unambiguously identified from numbered primary source, emit a REVIEW rather than silently omitting the receipt (within the 25-record cap). Cite the relevant inspected endpoint/flow and preserve method/route/symbol when multiple endpoints share a line. If the entry was not inspected, the S-ID is absent, or its identity is ambiguous, omit REVIEW; do not claim source-backed coverage on hints alone. If the receipt cap is reached, report LIMIT for uncredited surface review rather than silently claiming it. The caller validates S-ID, assigned PRIMARY_FILE/range, actual reviewed entry and concrete evidence before raising coverage; an unsupported/empty comment or a context-only read is insufficient.

A check-specific assessment of the **assigned PRIMARY_FILE portion** uses a short **two-line** block (at most 16, only relevant assigned SEC IDs, no synthetic ID):

```text
ASSESSED SEC-031
src/Files.cs:18-24 | Reviewed filename flow and path containment checks in this primary range
```

The second line is a numbered `PRIMARY_FILE:line[-endLine] | concrete check-specific observation` **inside the assigned primary range**. It must describe the actual examined behavior/control or a grounded reason no relevant operation exists; a copied rule title, generic "checked" or "safe" is invalid. `ASSESSED` proves at most review of that **one assigned portion** for that SEC; it does not mean a whole-file scan, confirmed vulnerability, or absence of flaws. It is compatible with a FINDING for the same SEC when risky behavior is observed. The caller validates the actual native result under its returned handle, ownership, assignment and coordinate bounds, check-specific reasoning, material dependency context and returned DONE before crediting that portion. The Finder owns actual numbered reads and local source-operation accounting; the caller does not require internal tool transcripts. Missing or rejected ASSESSED leaves the check unassessed even when DONE is valid. On a large file each independently assigned range needs the appropriate ASSESSED evidence; The File Scanner combines in MODE=full only valid per-portion assessments before it can record a completed **whole-file/SEC** row after candidate resolution. Small-model agents must not generate arrays, counters, coverage summaries or per-file history.

Read-only auxiliary files (caller, configuration, service, policy, sink) are `CONTEXT`, **never** PRIMARY_FILE. An anchor located in CONTEXT is not a valid ASSESSED receipt for the current task. Reading CONTEXT does not inspect or close that other file as an audit target. When needed context is unknown, report LIMIT and omit affected ASSESSED. If a SEC category was not examined or is outside the user's selected goal, emit no ASSESSED for it.

Other allowed records:
- `LIMIT explanation` — unknown/unreadable/truncated/uninspected assigned file/line interval, missing adjacent caller/guard context, exhausted local source-operation allowance or candidate cap; can repeat. The caller retains unfinished intervals.
- `NO_FINDINGS` — exactly when there are no FINDING records; never means secure.
- `DONE` — optional final line only when the complete *exact* assigned primary FILES or inclusive `PRIMARY_FILE:first-last` RANGES were examined through numbered source tools. It covers **only the primary assigned portion**, never a context-read file, unassigned suffix, other SEC check or whole project. Do not emit when relevant work or limitations remain.
- `BLOCKED: explanation` — only when required skill/tools/delegation are unavailable and no successful output is possible.

Each fresh Finder follows `references/source-reading.md`: at most 10 source read/search calls total across PRIMARY_FILE and CONTEXT, ≤100 numbered source lines/read, ≤40 search matches/call and ≤8 KiB per source-bearing response. Metadata and installed-instruction reads do not consume the 10 calls. Load the complete assigned Skill/guardrails and only relevant SEC sections. If a neighboring caller/control is outside authorized SCOPE or cannot be inspected within local limits, report uncertainty with LIMIT, not a completed ASSESSED. The existing FINDING/REVIEW blocks remain unchanged; ASSESSED is the only added block.

For a Finder assignment containing `goal_mode=type|hypothesis`, `vulnerability_focus` is mandatory and every FINDING and REVIEW must pertain to that exact TYPE/HYPOTHESIS even if `allowed_check_ids` contains broader SEC groups or `surface_context` contains unrelated entries. **A focused response may validly contain only source-backed FINDING/REVIEW blocks without DONE or ASSESSED**. These are evidence of a specific candidate/entry, not proof of reading an entire assigned range or assessing an entire SEC category. The parent still validates native identity and numbered source evidence before creating any Investigator task. Unrelated operations may be read only as bounded material CONTEXT, not emitted as separate candidates, REVIEW or full-rule ASSESSED. If the focused field is missing or mismatched return only `BLOCKED: missing focused goal`; never silently broaden. A focused DONE closes only a genuinely read primary range, not the rule. `goal_mode=none|count` imposes no vulnerability filter and count is never a Finder quota.

No headers, counters, searched arrays, booleans, JSON, source snippets or invented line numbers. A successful result contains at least a FINDING, REVIEW, ASSESSED, LIMIT or NO_FINDINGS; if DONE is absent the caller considers **range coverage** incomplete, but for `goal_mode=type|hypothesis` this alone does not invalidate an otherwise valid source-backed FINDING/REVIEW or prevent independent candidate investigation. At the 12-finding cap, unfinished work must be LIMIT and no DONE. Allow one formatting-only retry using the same observed evidence. The caller validates the mandatory concrete FINDING comment in the actual native result for assignment, coordinate bounds and consistency. In full mode File Scanner passes the original suspicion to Investigator as an untrusted hypothesis alongside SEC ID and location; Root in smoke/discovery reports only the unverified candidate. It must not fabricate a missing explanation or treat a generic label as evidence. The caller independently checks locations and SEC ownership, never silently infers completion or a finding.
