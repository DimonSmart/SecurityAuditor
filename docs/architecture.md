# Architecture and data flow

[Back to README](../README.md) · [Usage](usage.md) · [Development](development.md)

SecurityAuditor is a declarative host-native multi-agent workflow. Roles are Skills loaded by ordinary fresh generic agents, not registered custom agent types or standalone services. The same canonical source tree serves Codex and Claude Code. The host executes the workflow; no MCP server or custom scanning runtime is required.

## Standard V2 pipeline

![File Selection, Security Triage, Universal Discovery, Investigator and independent Verifier](images/declarative-v2.svg)

### File Selection

Root validates TARGET/SCOPE and the file eligibility policy, then builds one deterministic order. Risk scoring affects order only; all eligible files, including zero-score files, remain represented. Every path operation follows the installed path gate.

### Security Triage

Root validates complete eligible files and packs deterministic batches using the selected order. A batch has at most four files, at most 16,384 UTF-8 source bytes total, and no individual file above 16,384 bytes. Limits are inclusive and enforced together. Files over the per-file limit bypass Triage and enter Discovery directly. Source is never truncated.

Each batch is a fresh, stateless native `security-internal-triage` task. Its unchanged system prompt contains compact descriptions of all 74 SEC checks. Standard task data contains only that batch's identifiers, relative paths, measured UTF-8 byte counts and validated TARGET/SCOPE; the Triage child reads each complete file into its own context without clipping, including a single physical line up to the 16 KiB file limit. A controlled isolated test may attach complete text directly. If integrity is uncertain, that file goes to Discovery. It returns one ID and Y/N per file. Missing or invalid output defaults to Y. No previous classification enters the next Triage task. N only suppresses initial Discovery of that file. N is not review coverage, proof of safety or persistent history, and the file remains available to all later agents as context.

### Universal Discovery

Discovery reviews bounded source packages and considers relevant risk classes together. Source ranges are numbered and complete, with fresh continuation tasks when local limits are reached. It returns candidates and observed entries/boundaries in a compact schema. Context reads support a claim but never earn primary coverage.

### Investigation and verification

Investigator independently traces a candidate's actor, input, guards, sink and impact. `not_issue` requires positive counterevidence against the entire claim. A plausible suspicion goes to a fresh independent Verifier, which reads source itself. Only a source-supported Verifier confirmation with impact and severity counts as a vulnerability; false positive also requires affirmative counterevidence. Inspector handles only a specific missing evidence link.

## Bounded work and results

Fresh generic agents receive concrete assignments and compact reference-based handoffs. Actual native handles bind each result to its role and task. Parents validate provenance, scope, assignments, grammar, counters and consistency, not hidden child transcripts. Source-reading agents independently inspect numbered source. Triage is the only whole-file stage and is bounded by the fixed byte/file limits.

Native agent concurrency is limited by the actual host. If only sequential execution is available, the report states effective concurrency one. Independent batches and eligible Discovery, Investigator and Verifier tasks may overlap only when the native interface exposes real live handles and retrievable results.

## Storage and lifetime

| Information | Owner | Lifetime and medium |
| --- | --- | --- |
| Installed Skills, rules, references and schemas | Root and delegated roles | Read-only installed files |
| Target source | Authorized readers | Read-only project files |
| Priority work files | Root | Private temporary directory outside TARGET and plugin, current run only |
| Triage assignments and classifications | Root | Bounded run-local routing only; no cross-task or cross-run classification history |
| Root coordination | Root | Bounded run-local budgets, cursors, results, deferred references and candidates |
| Native child results | Host; parents validate by actual handle | Available during the run subject to host access; no invented persistent store |
| findings.txt | Root | Optional persistent terminal candidate-review keys |
| reviewed-files.txt | Root | Optional verified whole-file Discovery receipts only |
| Final report | Root | Host session; optional explicit local OUTPUT |

Stateless runs never touch history. FullScan resets V2 review history once; IncrementalScan may reuse valid Discovery receipts without freshness checks, but Triage always reruns. Reports and history stay outside TARGET and installed plugin/cache.

No persistent task queue, source freshness database or durable range checkpoints exist. Missing or inaccessible state yields partial coverage, not invented completion. See the [history workflow](../src/references/root-history-workflow.md) and [usage](usage.md).

## Canonical references

- [74 SEC checks](../src/rules/security-code-audit-checklist.md), [compact Triage SEC map](../src/rules/security-triage-sec-map.md), and [SEC-to-CWE mapping](../src/rules/sec-to-cwe.md)
- [Public Skill](../src/skills/security-audit/SKILL.md), [Root workflow](../src/references/root-v2-workflow.md), [guardrails](../src/references/root-guardrails.md), [Discovery schema](../src/schemas/discovery-results.lines.md), and [candidate schemas](../src/schemas/investigation.lines.md)
- [Product intent](../.idd/intent/) and [engineering guardrails](../.idd/engineering/)

The diagrams explain the current architecture; canonical Skills and contracts remain authoritative. Examples are illustrative, not benchmark results.
