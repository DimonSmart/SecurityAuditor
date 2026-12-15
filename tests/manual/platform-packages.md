# Cross-host package acceptance

Use a separate authorized external project; never execute or edit TARGET. Test the same release on both native CLIs. Record host version, plugin version, installation path and actual native returned child IDs/results. Record unavailable tools or permissions as BLOCKED, not PASS.

## Static build

1. From a clean checkout run python scripts/build_plugins.py (or the PowerShell wrapper). Confirm the two marketplace trees and ZIPs. Build a second time; compare SHA-256 hashes.
2. Inspect the ZIPs: exactly one host's manifest, matching version, all 20 Skills and 74 SEC rules, no executable files, no agents/ auto-registration. Use claude plugin validate dist/claude and claude plugin validate dist/claude/plugins/security-auditor if CLI available.
3. Install using README. For Codex, also exercise the existing owned installer: Install, Status, Update, Uninstall, and the legacy marketplace collision behavior. Do not delete unrelated plugins or history.

## Native Fast Scan

Run the new Skill against a separate authorized sample project with known vulnerabilities and guarded counterparts, on each host:

- Codex: `$security-fast-scan`
- Claude Code: `/security-auditor:security-fast-scan`

Repeat with explicit TARGET and a narrower SCOPE. Verify the current model directly chooses its investigation strategy, produces actual source anchors and distinguishes source-supported findings from unresolved hypotheses. Verify no mandatory native delegation, full-audit inventory, scheduler, history access or coverage receipts, and no target edits, builds or execution. The report must disclose the lack of independent verification and actual limitations. Repeat with native delegation unavailable if possible. Record actual observations and unavailable capabilities; do not infer native acceptance from package validation alone.

## Native smoke

- Codex: $security-scanner MODE=smoke
- Claude Code: /security-auditor:security-scanner MODE=smoke (disable fork mode and retain at least two subagent layers; foreground completion).

Exactly one real fresh general-purpose Finder; actual native returned ID or handle and completed result, numbered bounded source, no Inventory or Investigator or Verifier, no target writes or history. A discovery listing or narrative is not a pass.

## Native full E2E

Run the same authorized sample in both hosts using MODE=full GOAL=type TYPE="Path Traversal" COUNT=1. Confirm native Inventory Coordinator → Inventory, Root → Scheduler and File Scanner → independent Finder, Investigator, Verifier with exact ROLE_SKILL references, no copied transcripts, intact contracts and budgets. Record any hidden traces as an observation limit. Confirm no TARGET edits/build/run, no simulated children, and no completed whole-file SEC receipt in focused mode. Also exercise the existing manual tests for unfocused history and large files on each host, adapting only the invocation and native tool names.

## CI trigger verification

Check that an ordinary branch push or PR update creates no plugin workflow run. After the workflows are on the default branch, manually dispatch Build plugins and confirm one Linux job runs, publication is skipped and the two ZIPs are uploaded. Optionally dispatch Plugin compatibility and confirm the three OS build and installer dry-runs; no publication. The dry-run does not exercise authenticated native CLI installation.

## Release verification

Run the root publication script with -DryRun to verify the next tag, then run without it in an authorized release checkout. Confirm that version.json matches the new annotated tag, only the tag starts Release plugins, both marketplace branches update together, and the GitHub Release contains both ZIP assets. Retry the same tag to verify idempotence; dispatch from main or a mismatched version tag must fail before publication. Register each branch from a fresh host installation, verify the discovered plugin version, and repeat smoke.
