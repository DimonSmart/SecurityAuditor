# Architecture and data flow

[Back to README](../README.md) · [Usage](usage.md) · [Development](development.md)

SecurityAuditor is a declarative host-native plugin with a standard multi-agent V2 workflow and a separate autonomous Fast Scan. Roles are Skills loaded by ordinary fresh generic agents, not registered custom agent types or standalone services. The same canonical source tree serves Codex and Claude Code. The host executes the workflow; no MCP server or custom scanning runtime is required.

## Scan strategies

| | Standard V2 audit | Fast Scan |
| --- | --- | --- |
| Search strategy | Fixed V2 pipeline | Chosen by the current model |
| Delegation | Native bounded role agents | No mandatory delegation |
| Findings | Independently verified confirmations | Source-supported findings; unresolved hypotheses separate |
| Coverage and history | Tracked coverage; optional review receipts | Targeted, stateless; no coverage receipts |

Fast Scan is a standalone [public Skill](../src/skills/security-fast-scan/SKILL.md) with its own checklist, safety boundaries and report requirements. It does not invoke V2 or its internal Skills. It is intended for capable models and serves as a single-model baseline; performance is not guaranteed. The remaining sections describe the standard V2 pipeline.

## Standard V2 pipeline

![File Selection, Universal Discovery, Investigator and independent Verifier](images/declarative-v2.svg)

### File Selection

Root validates TARGET/SCOPE and the file eligibility policy, then builds one deterministic order. Risk scoring affects order only; all eligible files, including zero-score files, remain represented. Every path operation follows the installed path gate.

### Universal Discovery

Every selected file goes directly to Universal Discovery. Discovery reviews bounded primary source in the same read, considers relevant risk classes together, and uses fresh continuation tasks when local limits are reached. It returns candidates and observed entries/boundaries in a compact schema. Context reads support a claim but never earn primary coverage. An originating file remains partial while any candidate from it is unresolved, even if all source lines were read.

### Investigation and verification

Investigator independently traces a candidate's actor, input, guards, sink and impact. `not_issue` requires positive counterevidence against the entire claim. A plausible suspicion goes to a fresh independent Verifier, which reads source itself. Only a source-supported Verifier confirmation with impact and severity counts as a vulnerability; false positive also requires affirmative counterevidence. Inspector handles only a specific missing evidence link.

## Bounded work and results

Fresh generic agents receive concrete assignments and compact reference-based handoffs. Actual native handles bind each result to its role and task. Parents validate provenance, scope, assignments, grammar, counters and consistency, not hidden child transcripts. Source-reading agents independently inspect numbered source. Discovery assignments stay within their profile limits and never truncate source.

Default native concurrency is up to eight agents, limited by host/model capacity and any valid explicit `MAX_PARALLEL_AGENTS`. If only sequential execution is available, the report states effective concurrency one. Independent Discovery, Investigator and Verifier tasks may overlap only when the native interface exposes real live handles and retrievable results.

## Storage and lifetime

| Information | Owner | Lifetime and medium |
| --- | --- | --- |
| Installed Skills, rules, references and schemas | Root and delegated roles | Read-only installed files |
| Target source | Authorized readers | Read-only project files |
| Priority work files | Root | Private temporary directory outside TARGET and plugin, current run only |
| Root coordination | Root | Bounded run-local budgets, cursors, results, deferred references and candidates |
| Native child results | Host; parents validate by actual handle | Available during the run subject to host access; no invented persistent store |
| findings.txt | Root | Optional persistent terminal candidate-review keys |
| reviewed-files.txt | Root | Optional verified whole-file Discovery receipts only |
| Final report | Root | Host session; optional explicit local OUTPUT |

Stateless runs never touch history. FullScan resets V2 review history once; IncrementalScan may reuse valid Discovery receipts without freshness checks. Reports and history stay outside TARGET and installed plugin/cache.

No persistent task queue, source freshness database or durable range checkpoints exist. Missing or inaccessible state yields partial coverage, not invented completion. See the [history workflow](../src/references/root-history-workflow.md) and [usage](usage.md).

## Canonical references

- [74 SEC checks](../src/rules/security-code-audit-checklist.md) and [SEC-to-CWE mapping](../src/rules/sec-to-cwe.md)
- [Public Skill](../src/skills/security-audit/SKILL.md), [Root workflow](../src/references/root-v2-workflow.md), [guardrails](../src/references/root-guardrails.md), [Discovery schema](../src/schemas/discovery-results.lines.md), and [candidate schemas](../src/schemas/investigation.lines.md)
- [Product intent](../.idd/intent/) and [engineering guardrails](../.idd/engineering/)

The diagrams explain the current architecture; canonical Skills and contracts remain authoritative. Examples are illustrative, not benchmark results.
