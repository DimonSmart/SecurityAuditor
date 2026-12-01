# Nested native Codex delegation — repeatable gate (Stage 2)

**Stage 2 historical gate; Stage 3 also requires `tests/manual/inventory-coordinator.md`. Project-owner decision (2026-11-14): proceed under the assumption that Root → File Scanner → Finder nested smoke succeeded.** This does not constitute native execution captured or independently verified in the historical GitHub editing session. A real installed Codex session can rerun this gate under the current result-validation protocol below. Never substitute a fake child or a narrative for an actual spawned child's returned result. The production File Scanner no longer uses the earlier `PROBE=nested-finder` mode.

Use an authorized **separate, read-only C# TARGET** and an actual installed plugin, not this source checkout as TARGET. Start a genuine full scan with minimal budgets:

```text
$security-scanner MODE=full SCAN_MODE=FullScan
TARGET=<absolute authorized C# project>
SCOPE=<small authorized subtree>
MAX_INVENTORY_BATCHES=1 MAX_WAVES=1 MAX_INVESTIGATIONS=1
```

Inspect the **actual** live native agent execution. Use ordinary generic agents assigned role Skills, not registered role types; record each actual spawn-returned handle (`task_name` or ID, without a UUID requirement):

1. Root loads installed `security-audit/SKILL.md` and delegates a fresh Inventory Coordinator, which delegates Inventory (even if its budget leaves inventory partial).
2. Root creates one fresh generic Scheduler and receives an actual NEXT with PRIMARY_FILE, CHECKS and Finder ROLE.
3. Root creates one fresh `security-internal-file-scanner` child, passing precisely that NEXT, budgets and installed absolute ROLE_SKILL.
4. File Scanner spawns and waits for a genuine further generic Finder, which loads its actual installed specialist SKILL.md and produces numbered source reads.
5. File Scanner validates the actual Finder result's provenance, assigned scope/SEC, contiguous reported primary coverage, ASSESSED, DONE, byte/line limits and limitations. It does not require hidden Finder tool transcripts or reread Finder's source proof. Finder must still genuinely read numbered source and report truthful EOF, truncation and incomplete work; reported partial work cannot become COMPLETE.
6. Scanner v2 returns `FILE` followed by `EOF n`; Root validates that count against physical metadata including blanks and an unterminated final line before accepting COMPLETE. This coordinate-metadata check does not require internal Finder transcripts or repeat its substantive evidence review. All metadata and CONTEXT paths pass SCOPE before the operation; see [0.13.2 regressions](protocol-0.13.2.md).

Record actual Scanner and Finder handles, absolute installed paths, scope/file/SEC inputs, native spawn/wait results, returned source intervals/limits, exact File Scanner CHECK/END and any saved complete history receipt. Inspect child tool traces when exposed and identify separately which source reads the tester independently observed. Coverage accepted by a parent is labeled **based on accepted child results**. The original direct MODE=smoke must still create exactly one Files Finder without File Scanner.

## Ordinary nested agents without internal trace

Run the gate on a host where native generic spawn/wait returns real handles and child results but the parent cannot access internal child tool-call/output transcripts. Do not add tools, wrappers or a registered role type to obtain those transcripts.

- Confirm Root → Coordinator → Inventory and Root → File Scanner → Finder complete through actual returned handles (including `task_name` handles when supplied by the host).
- On a small file that fits the assigned cap, require a genuine Finder numbered read and a truthful result with all assigned ASSESSED records and DONE; Scanner validates that returned contract and may return CHECK COMPLETE after all candidate gates close. Parent source rereads and transcript retrieval are not required.
- For an actual candidate, Investigator and a separate Verifier independently read the source; their returned decisions and provenance must satisfy the ordinary evidence gates.
- Expect successful completion when the actual returned results satisfy the contracts. Lack of an internal trace alone must not produce LIMIT/PARTIAL/BLOCKED. A real denied source read, incomplete result or unresolved candidate still prevents completion.
- Record PASS only for the observed native delegation/result-contract behavior, with coverage **based on accepted child results** and `internal trace unavailable; child reads not independently observed` where applicable. Do not claim an independent source-read pass, replace a missing child result with prose, or fabricate observations.

**Historical observed outcome:** no live session trace was attached to this document. Owner accepted the gate as an implementation prerequisite; actual end-to-end pass/fail, including the no-internal-trace case, must be recorded separately using real Codex. This plan update records no new run. See `tests/manual/file-scanner.md` for complete acceptance.

## Waiting and reusing a native slot in Codex

Use a host with a small agent-slot limit that supports nesting and a run with more sequential assignments than available slots. Observe a wait returning while a child is still running. Its parent must wait again on the same handle. After terminal delivery, preserve the result and any required page references, release the finished slot where supported, and accept the next assignment. Verify that pending waits caused zero retries, zero duplicate launches and no user prompt. An explicitly failed child must still follow the ordinary bounded recovery rules.
