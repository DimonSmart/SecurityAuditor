# Nested native Codex delegation — repeatable gate (Stage 2)

**Stage 2 historical gate; Stage 3 also requires `tests/manual/inventory-coordinator.md`. Project-owner decision (2026-11-14): proceed under the assumption that Root → File Scanner → Finder nested smoke succeeded.** This does not constitute a native trace captured or independently verified in this GitHub editing session. A real installed Codex session can rerun this gate. Never use a fake child or prose result in place of native traces. The production File Scanner no longer uses the earlier `PROBE=nested-finder` mode.

Use an authorized **separate, read-only C# TARGET** and an actual installed plugin, not this source checkout as TARGET. Start a genuine full scan with minimal budgets:

```text
$security-scanner MODE=full SCAN_MODE=FullScan
TARGET=<absolute authorized C# project>
SCOPE=<small authorized subtree>
MAX_INVENTORY_BATCHES=1 MAX_WAVES=1 MAX_INVESTIGATIONS=1
```

Inspect the **actual** live native agent execution:

1. Root loads installed `security-audit/SKILL.md` and delegates a fresh Inventory Coordinator, which delegates Inventory (even if its budget leaves inventory partial).
2. Root creates one fresh generic Scheduler and receives an actual NEXT with PRIMARY_FILE, CHECKS and Finder ROLE.
3. Root creates one fresh `security-internal-file-scanner` child, passing precisely that NEXT, budgets and installed absolute ROLE_SKILL.
4. File Scanner spawns and waits for a genuine further generic Finder, which loads its actual installed specialist SKILL.md and produces numbered source reads.
5. The File Scanner can inspect the nested Finder's real numbered tool calls, outputs, byte totals and truncation. Validate that accepted CHECK COMPLETE has actual contiguous primary source and ASSESSED. If hidden or partial, CHECK PARTIAL or END blocked is the **expected safe result**; never accept fake completeness.

Record two actual child IDs (Scanner and Finder), absolute installed paths, scope/file/SEC inputs, native spawn/wait outputs, concrete numbered line intervals, truncation flags, exact File Scanner CHECK/END and any saved complete history receipt. A text-only Finder summary is not proof of source trace visibility. The original direct MODE=smoke must still create exactly one Files Finder without File Scanner.

**Observed outcome:** no live session trace is attached to this document. Owner accepted the gate as an implementation prerequisite; actual end-to-end pass/fail must be recorded separately using real Codex. See `tests/manual/file-scanner.md` for complete acceptance.
