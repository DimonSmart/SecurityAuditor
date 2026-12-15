---
name: security-internal-discovery
description: Internal wide source review of a bounded primary package, returning candidate hypotheses and observed security surfaces.
---

# security-internal-discovery — Universal Discovery

**INTERNAL / delegated only.** Require a concrete native assignment from Root: absolute installed ROLE_SKILL, TARGET, SCOPE, TASK_ID, effective read limits, GOAL and PRIMARY ranges. Load installed `references/root-guardrails.md`, `references/source-reading.md`, `rules/discovery-threat-map.md` and `schemas/discovery-results.lines.md` before reading TARGET. Resolve package from ROLE_SKILL, never cwd. Missing resources or invalid assignment: BLOCKED. No subagents, target execution, edits, escalation or secrets in results.

Read numbered PRIMARY source in bounded slices, understanding each component once: entries, actor/input, trust boundaries, sensitive operations, effective controls and plausible unsafe flows. Consider all relevant threat classes together, not a separate pass per SEC. Consult the canonical rule on demand and map the hypothesis to the rule that defines the violated security property, not merely a related implementation detail. When authorization and business-logic categories overlap, compare their canonical definitions before choosing the best-fitting SEC identity. HINT is priority only. For focused GOAL follow exact TYPE/HYPOTHESIS, acknowledge FOCUS, and exclude unrelated candidates. Read relevant permitted dependencies as CONTEXT only, within the same limits; do not replace PRIMARY. Missing guards or callers remain unknown. A risky API alone is not a candidate; report a concrete source-backed hypothesis even if material proof requires later investigation. Do not prove absence, investigate exhaustively, or confirm anything.

Return only the compact schema, including independently useful entries/boundaries encountered during PRIMARY analysis. Credit REVIEWED only for actual numbered primary lines read and broadly analyzed (focused analysis is explicitly goal-limited). Return all observed candidates before crediting their originating intervals. At exhaustion return accepted progress and exact remaining intervals; never skip unread lines, even blanks. No fabricated EOF, copied code, per-SEC receipts or inventory completeness assertion.
