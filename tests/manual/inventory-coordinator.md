# Inventory Coordinator — Stage 3 native Codex acceptance (manual)

**Status: NOT RUN (no native Codex child traces captured in this GitHub editing session).** This is an executable *human test plan*, not fabricated evidence of a passing LLM test. Use an installed plugin from the exact revision under test, a separate explicitly authorized **read-only TARGET** and real native Codex generic subagents. Inspect spawn/wait IDs, installed role paths, numbered tool calls/outputs, actual source bytes and truncation flags. Do not run or modify the audited TARGET. Do not replace LLMs with scripted response fixtures, mock agents or prewritten outputs. An LLM text reply **alone** cannot prove source coverage.

## Setup

Use separate small ASP.NET Core sample TARGET with ordinary file, a large source file (far above 8192 UTF-8 bytes with distant declarations and long declaration-free gaps), two different endpoints on one declaration line, an optional B with FOR on that same line, group/controller policies, a source-backed non-HTTP entry, and a larger version with at least 150 distinct endpoints (six or more source folders). Use real numbered reads (`rg -n` or `nl -ba`) and read-only metadata. On a small local model (for example `gpt-oss:20b` through a genuinely supported Codex model provider), also repeat bounded Coordinator/Inventory cases and preserve the model version and real traces; testing an Ollama chat response without native Codex delegation is **not** a substitute.

Example real user commands (replace placeholders only with real authorized paths):

```text
$security-scanner MODE=full TARGET=<absolute-authorized-sample> SCOPE=src MAX_INVENTORY_BATCHES=12 MAX_WAVES=1 MAX_INVESTIGATIONS=1 MAX_MAP_SOURCE_BYTES=8192
$security-scanner MODE=full TARGET=<absolute-authorized-sample> SCOPE=src MAX_INVENTORY_BATCHES=2 MAX_WAVES=1 MAX_INVESTIGATIONS=1 MAX_MAP_SOURCE_BYTES=8192
$security-scanner MODE=smoke TARGET=<absolute-authorized-sample> SCOPE=src
```

For a before/after semantic comparison, use installed prior and current release against identical immutable TARGET/SCOPE/model/budget/SCAN_MODE state, noting nondeterminism in LLM output; compare evidence/coverage/limits, not incidental prose. Use isolated external report/history directories as the pre-existing history rules require.

## 12 required native scenarios and pass gates

1. **Native nesting:** Root loads installed `security-audit` and creates one real fresh generic `security-internal-inventory-coordinator` (actual child ID), which loads its entire installed Skill and spawns/waits for a **different fresh** generic `security-internal-inventory`. Root must not spawn Inventory/Map itself. Trace must prove Coordinator can inspect child numbered tool output; otherwise blocked/partial, not complete.
2. **Large file:** Coordinator uses physical-line/byte preflight to assign contiguous `RANGES` across at least two fresh Inventory children; verify their distinct native IDs, bounded MAX_MAP_SOURCE_BYTES per child, no inherited source/transcripts, and cumulative batches without reset. Last verified line in MORE is supported by contiguous actual numbered reads; the next range starts without a gap.
3. **No entry file:** A file with no demonstrated external trigger produces exactly F+END in Inventory v5 only when all physical lines are verified through real EOF; Coordinator counts it inspected but adds no invented E and no fake S ID.
4. **No-progress MORE:** Supply a case where an Inventory child naturally stalls or outputs repeated/nonadvancing cursor. Require Coordinator to reject credit, preserve PENDING and report partial/LIMIT. A syntactically plausible MORE lacking read evidence is also invalid; formatting retries cannot invent reads.
5. **Truncated tool response:** Trigger or observe source read truncation, denied output, hidden child trace or unread suffix. False END must be rejected, with no confirmed file completion or invented entries/boundaries; credit the actual child batch against the global cap even on failure.
6. **Same-line routes:** At least two distinct HTTP endpoints share an exact numbered line. They must receive **different S IDs** and not be overwritten/deduped by `path:line` alone. Paginated index shows a distinguishing descriptor for each.
7. **Ambiguous FOR:** A boundary FOR= references that same line with two E observations. Retain both E and B, leave association explicitly unresolved, do not arbitrarily choose first/last/all; verified END may still be valid.
8. **≥150 endpoints / index pages:** With adequate explicitly raised inventory batch budget, process at least 150 demonstrated unique E via fresh bounded Inventory tasks, then bounded registry pages (≤25 per page). Verify unique monotone S IDs, stable duplicate identity across pages and fresh Coordinator continuation, no lost endpoints, no double-count and actual accessibility of old pages. If host cannot supply exact prior registry lookup, **partial with that limitation is correct**; claiming complete is a failure.
9. **Global exhaustion:** `MAX_INVENTORY_BATCHES=2` across any number of Coordinator continuations means no more than two real Inventory child launches, including failed spawns. Unprocessed files/ranges and ENUM_AFTER appear with truthful partial, never complete or 100%.
10. **Real Map:** Coordinator—not Root—creates real Map native child with verified compact Inventory anchors and a distinct source-byte cap. Accept at most six supported `P category` source-backed priorities, pass them to Scheduler as hints; a no-priority/invalid Map is not a reason to exclude unrelated authorized files or block otherwise valid scanning.
11. **Scanner states and history:** Root checks a later `SURFACE Snnnn` against a real Coordinator index page. `assigned` is not `reviewed`; only trace-backed File Scanner REVIEW / Investigator / Verifier can advance relevant exclusive state, and candidate attribution cannot rely only on same line, file or SEC. Confirm unchanged `findings.txt` and `reviewed-files.txt`; FullScan reset once / IncrementalScan skips valid completed file/SEC pairs. MODE=smoke still exactly one direct Files Finder.
12. **Before/after behavior:** With same immutable TARGET/SCOPE and budgets, compare prior workflow and Stage 3 for verified enumeration completeness, accepted E/B semantics, unknown controls, GOAL=count stop-only behavior, all SEC rules and File Scanner assigned CHECKS/ROLE (not changed by Map priorities). Native Coordinator proof may differ, but never claim more coverage with weaker evidence. Inspect memory/context pressure at Root, Coordinator, fresh Inventory tasks and index paging: bounded state, no raw transcript accumulation.

## Record **actual observations**, not expected output

For each scenario write down date, installed commit/version, full command, model name/tag, TARGET/SCOPE (redact private paths if publishing), actual Root/Coordinator/Inventory/Map/Scanner agent IDs, role paths, child native trace location, read intervals and bytes, source EOF check, real Inventory and Coordinator flat responses, accepted/rejected counts and ID pages, final stop/status/limits, and PASS/FAIL/BLOCKED with reason. Record both parent/child IDs; screenshots, filenames or chat prose without native trace do not count. For the small-model run note whether model access through Codex is supported and whether its actual generic nested delegation worked.

### Results log

| Case | Date / model / installed commit | Actual trace or evidence | Result |
| --- | --- | --- | --- |
| 1–12 | Not run in this GitHub editing session | No native Codex execution/trace available here | NOT RUN |
| Small local LLM | Not run in native Codex in this session | No supported native provider trace captured | NOT RUN |

A declarative schema/Skill review or isolated Ollama prompt test may be logged separately as **non-native**, but must never be marked an end-to-end acceptance pass.
