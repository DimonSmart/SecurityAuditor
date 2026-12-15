# Cross-platform package acceptance

Build and validate the generated Codex and Claude Code packages from the same canonical source tree. Do not edit `dist/` by hand.

## Static checks

Run `python3 scripts/build_plugins.py --platform all`. Confirm the skill set contains the public audit/launcher and `security-fast-scan` plus Discovery, Investigator, Verifier and optional Inspector roles; all 74 canonical SEC entries are present; local package links resolve; no executable audit helper ships in either archive.

## Native Fast Scan

Run the separate Skill against a separate authorized sample project with known vulnerabilities and guarded counterparts, on each host:

- Codex: `$security-fast-scan`
- Claude Code: `/security-auditor:security-fast-scan`

Repeat with explicit TARGET and a narrower SCOPE. Verify the current model directly chooses its investigation strategy, produces actual source anchors and distinguishes source-supported findings from unresolved hypotheses. Verify no mandatory native delegation, full-audit inventory, scheduler, history access or coverage receipts, and no target edits, builds or execution. The report must disclose the lack of independent verification and actual limitations. Repeat with native delegation unavailable if possible. Record actual observations and unavailable capabilities; do not infer native acceptance from package validation alone.

## Native checks

Where each host and model is available, install the package in a fresh host session and run the same inert target with the same scope, permissions, stage budgets and model. For the Luna-only benchmark, use only the host-confirmed `gpt-6-luna`; if a host cannot run that ID, record it as unavailable instead of substituting a model.

Require actual native returned handles and results for Universal Discovery, Investigator and independent Verifier. Confirm each agent reads its assigned Skill from the same installed package, the target remains read-only, selected files go directly to bounded Discovery, and the final report distinguishes file coverage from candidate and verification outcomes. A plugin listing or a root narrative without real role outputs does not pass native delegation acceptance.

Record package revision, host/CLI version, model ID, target snapshot, scope, native handles when visible, results, effective concurrency and missing telemetry separately for each platform. A pass on one host does not imply a pass on the other.
