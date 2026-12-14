# Installation

SecurityAuditor is a native declarative plugin for Codex and Claude Code. The host and model must support native tool calls and two levels of child agents for a full audit. Installing the plugin alone does not establish that delegation works.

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

Alternatively use `python scripts/build_plugins.py`. Both packages are generated in `dist/<platform>/`, with plugin contents in `plugins/security-auditor/` and matching marketplace descriptors. Deterministic ZIPs are written to `dist/security-auditor-<platform>.zip`. Do not edit generated files.

### Claude Code

Use a current Claude Code version with generic nested Agent delegation. Disable conversation fork mode and ensure sufficient native depth (at least two layers, default three); merge this into existing user settings, do not overwrite them:

```json
{"env":{"CLAUDE_CODE_FORK_SUBAGENT":"0","CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH":"3"}}
```

From a terminal, register the generated marketplace and install:

```text
claude plugin marketplace add /absolute/path/to/SecurityAuditor/dist/claude
claude plugin install security-auditor@security-auditor-local
```

Or run from an authorized project directory with `claude --plugin-dir /absolute/path/to/SecurityAuditor/dist/claude/plugins/security-auditor`. Open a fresh session in the target project:

```text
/security-auditor:security-scanner MODE=smoke
/security-auditor:security-scanner MODE=full SCAN_MODE=FullScan
```

### Codex

From the source checkout use the existing development installer (it now builds the Codex package first for Install/Update):

```powershell
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Install
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Update
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status
pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Uninstall
```

Or register the generated marketplace directly, without the installer:

```text
codex plugin marketplace add /absolute/path/to/SecurityAuditor/dist/codex
codex plugin add security-auditor@security-auditor-local
codex plugin list --json
```

Do not mix the installer-owned marketplace with a direct registration of the same name. Deregister the old marketplace first using native CLI commands when switching. Restart the host after installation/update and open a target project:

```text
$security-scanner TARGET="/path/to/project"
$security-scanner MODE=smoke
$security-scanner MODE=full SCAN_MODE=FullScan
$security-scanner MODE=full SCAN_MODE=IncrementalScan
$security-scanner MODE=full GOAL=count COUNT=3
```

For an unattended, stateless Codex CLI run from a project folder:

```sh
codex -a never exec --skip-git-repo-check -s read-only -c 'agents.max_depth=2' '$security-scanner TARGET="/absolute/path/to/source folder"'
```

V1 full mode needs a host and model that support native tool calls and two levels of child agents. Experimental MODE=fast uses only one child level. Actual concurrent completion must be verified with the native host; sequential operation is the safe fallback. This invocation sets that depth for one session and returns the report to the terminal. The selected folder may be outside the current working directory if the host grants read access.

## Verify the installation

Run smoke mode in an authorized target project. It must return an actual native Finder handle and a valid child result. A plugin listing alone is not a pass. See [cross-host acceptance](../tests/manual/platform-packages.md) and [usage](usage.md).
