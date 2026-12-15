# IDD Intent Index

This index helps humans and Coding Agents find relevant current intent documents.
It is not the source of truth.

Current `IDD-NNNN` documents directly under `.idd/intent/` contain normative
product intent, ADRs, or active spikes.

`GLOSSARY.md`, when present, is an optional unnumbered vocabulary support file
and is not listed in this index.

Git history is the source for deleted or previous document versions.

For shared or cross-cutting product intent, use `Area`, `Notes`, or equivalent
discovery metadata to make the scope obvious to planners. Existing projects do
not need a schema migration; keep their current INDEX shape when it already
communicates this information.

Implementation-only durable constraints belong in the optional
`.idd/engineering/` layer, not in this index.

## Current documents

The `Document` column contains stable `IDD-NNNN` identifiers only. Do not put
filenames, file paths, or Markdown links in this column. Resolve an identifier to
the unique current `.idd/intent/IDD-NNNN.*.md` file when the document must be
opened.

| Document | Role | Area | Notes |
| --- | --- | --- | --- |
| IDD-0001 | Spec | Audit purpose and modes | Cross-cutting entry points and outcomes |
| IDD-0002 | Spec | Agent coordination and small LLMs | Fresh generic role agents, bounded Discovery, independent result validation |
| IDD-0003 | Spec | Finding evidence and verification | Candidate lifecycle and confirmed results |
| IDD-0004 | Spec | Target and artifact safety | Read-only target and report handling boundaries |
| IDD-0005 | Spec | Scan history | User-controlled history reset and IncrementalScan reuse of whole-file Discovery receipts |
| IDD-0006 | Spec | Surface observations and trust boundaries | Scoped entry-point observations inside Universal Discovery |
| IDD-0008 | Spec | Autonomous complete audit | Fixed file priority, continuation after local limits/errors, truthful completeness |
| IDD-0009 | ADR | Approved V2 architecture | Direct Universal Discovery; sole standard pipeline; benchmark results retained as historical rationale |
| IDD-0010 | Spec | Autonomous Fast Scan | Separate single-model strategy, targeted findings, no orchestration or history |

- [IDD-0007: Portable plugin packaging](IDD-0007.spec-portable-plugin-packaging.md)
