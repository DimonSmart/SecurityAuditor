# Universal Discovery results

Input is a fresh native assignment: TASK_ID, ROLE_SKILL, TARGET, SCOPE, PROFILE, effective read limits, GOAL, exact TYPE/HYPOTHESIS when required, one or more PRIMARY relative/path:start-end (physical inclusive intervals), optional HINT category and CONTEXT path/range. Paths with spaces are literal: parse a coordinate from its final colon and numeric suffix; for ENTRY/BOUNDARY use the delimiter " | ". Never pass full source when bounded numbered reads are required. Empty files are handled by Root metadata, not fake numbered ranges.

Output is plain UTF-8 lines, no fences. Example grammar (not evidence):

REVIEWED src/Orders.cs:1-80
ENTRY src/Orders.cs:12 | HTTP GET /orders
BOUNDARY src/Data.cs:42 | database; control unknown
CANDIDATE SEC-015
ANCHOR src/Data.cs:42
CLAIM Untrusted search value may reach a raw database query
REF src/Orders.cs:12-19
REF src/Data.cs:40-45
END_CANDIDATE
CONTINUE src/Orders.cs:81-100
LIMIT Local source operation allowance exhausted
END

For focused work first emit FOCUS type or FOCUS hypothesis; Root retains the unchanged exact focus, and REVIEWED is goal-limited only. REVIEWED and CONTINUE use assigned PRIMARY intervals, disjoint, within physical EOF. Every omitted or unaccepted assigned line stays pending. ENTRY and BOUNDARY must anchor actual primary observations, with concise kind/identity and known/unknown control; additional CONTEXT facts are candidate REF only. CANDIDATE blocks require one canonical SEC, one numbered ANCHOR, a concrete single-line CLAIM, and at least one numbered REF; include at least one REF in assigned PRIMARY identifying the originating observed flow. All evidence must be genuinely read within original SCOPE. Multiple candidates/observations are permitted; never omit observed hypotheses and then claim the affected review complete. LIMIT explains partial, truncated, focused or unknown work. END closes the response, not the audit. If no required tools/instructions are available return BLOCKED: reason. No severity, confirmation, ASSESSED or SEC coverage. A malformed block cannot authorize coverage of its originating assignment unless independent provenance and complete candidate accounting are established.
