# Installation

SecurityAuditor is a declarative native plugin for Codex and Claude Code. Every standard audit uses the same V2 pipeline: File Selection → Universal Discovery → Investigator → independent Verifier. The host must support native generic agents and enough nesting for these stages. The separate Fast Scan uses the current model's read-only tools and does not require child-agent support; see [Fast Scan usage](usage.md#fast-scan-autonomous-scan).

[Back to README](../README.md) · [Usage](usage.md) · [Development](development.md)

## Install from a published marketplace

The release workflow publishes ZIP archives and marketplace-only branches after a successful release. See [GitHub Releases](https://github.com/DimonSmart/SecurityAuditor/releases).

- Codex marketplace source: `DimonSmart/SecurityAuditor@release/codex`
- Claude Code marketplace source: `DimonSmart/SecurityAuditor#release/claude`

Use a local checkout of the corresponding marketplace branch if your host does not accept ref syntax. Do not mix installer-managed and directly registered marketplaces of the same name.

## Build and install from source

Development prerequisites: Python 3.10+ (standard library only); PowerShell 7+ is optional. From the repository root:

```powershell
pwsh ./scripts/Build-Plugins.ps1
pwsh ./scripts/Build-Plugins.ps1 -Platform Claude
pwsh ./scripts/Build-Plugins.ps1 -Platform Codex
```

Alternatively use `python3 scripts/build_plugins.py`. Both packages are generated in `dist/<platform>/`, with plugin contents in `plugins/security-auditor/` and matching marketplace descriptors. Deterministic ZIPs are written to `dist/security-auditor-<platform>.zip`. Do not edit generated files.

### Claude Code

Use a current Claude Code version with generic nested Agent delegation. Disable conversation fork mode and ensure sufficient native depth (default three); merge this into existing user settings, do not overwrite them:

```json
{"env":{"CLAUDE_CODE_FORK_SUBAGENT":"0","CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH":"3"}}
```

The audit uses up to eight parallel agents by default when the host and model support it. Register the generated marketplace and install:

```text
claude plugin marketplace add /absolute/path/to/SecurityAuditor/dist/claude
claude plugin install security-auditor@security-auditor-local
```

Or run from an authorized project directory with `claude --plugin-dir /absolute/path/to/SecurityAuditor/dist/claude/plugins/security-auditor`. Start a fresh session in the target project and request the audit without an algorithm selector, for example: “Review this project for security issues.”

### Codex

Use the development installer (it builds the package first for Install/Update):

```powershell
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Update
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Uninstall
```

Or register the generated marketplace directly:

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor/dist/codex
codex plugin add security-auditor@security-auditor-local
codex plugin list --json
```

Do not mix the installer-owned marketplace with a direct registration of the same name. Restart the host after installation/update. Invoke `$security-scanner` in the authorized target project. The installed Skill resolves TARGET to the current workspace by default; explicit TARGET and SCOPE are supported. V2 is the only standard audit algorithm. For a separate autonomous audit, invoke `$security-fast-scan` in Codex or `/security-auditor:security-fast-scan` in Claude Code.

For a read-only unattended Codex CLI run:

```sh
codex --ask-for-approval never exec --model gpt-6-luna --skip-git-repo-check --sandbox read-only '$security-scanner TARGET=/absolute/path/to/project SCOPE=.'
```

Use a model supported by your host for ordinary audits. The historical comparison protocol is archived in [tests/benchmark](../tests/benchmark/historical-experiment-protocol.md).

## Verify the installation

Run the [native acceptance scenarios](../tests/manual/declarative-v2.md) in an authorized inert target. Also run the [native Fast Scan checks](../tests/manual/platform-packages.md#native-fast-scan) on each host. A plugin listing proves discovery only. Acceptance requires actual native role launches and returned results for Discovery, Investigator and independent Verifier, with target read-only and no invented coverage.
