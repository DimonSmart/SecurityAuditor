# Local installer: Codex JSON output and stderr acceptance (manual)

The maintenance script `scripts/Install-LocalPlugin.ps1` requires PowerShell 7+ and a Codex CLI exposing the plugin commands. This manual regression does not run as a CI suite. Use an owned local marketplace and a disposable test account or a CLI shim in a separate isolated environment. Never use the real audited TARGET.

## Stream separation

1. Arrange for `codex plugin list --json` to exit 0, write syntactically valid plugin-list JSON to **stdout** and write `Warning: experimental plugin support` to **stderr**. Repeat for `plugin marketplace list --json` and `plugin add ... --json`.
2. Run `pwsh ./scripts/Install-LocalPlugin.ps1 -Mode Status` and, for an installer-owned package, `-Mode Update`. The warning may appear on PowerShell's warning stream, but `ConvertFrom-Json` must see only stdout JSON. Update must verify the installed package as before.
3. Supply malformed stdout beginning with `Warning:` and a successful CLI exit. The installer must fail with a clear **invalid JSON on stdout** diagnostic; it must not silently discard stdout lines or treat them as valid metadata.
4. Supply a nonzero CLI exit with different stdout/stderr messages. The installer must report the exit code and both streams, not continue as success.
5. Check that the temporary `security-auditor-codex-*.stderr` capture file is removed on success and failure.
6. Confirm `-Mode Status` remains read-only and `-Mode Update` preserves existing rollback behavior if a later installation command fails. With stdout-only valid JSON, the installed plugin fingerprint must match the checkout.

7. **Empty stderr:** On a successful `codex plugin list --json` with valid JSON on stdout and **zero bytes on stderr**, `-Mode Status` and `-Mode Update` must not throw a null-valued method exception. The empty redirected stderr file is equivalent to an empty string.
8. **Empty stdout:** With exit code 0 and no stdout, with or without a warning on stderr, the installer must report `invalid JSON on stdout` and `empty stdout (expected JSON)`, never a null-valued method exception.
9. **Both streams empty:** A command exiting 0 with neither stdout nor stderr must follow the same explicit empty-stdout failure path, with temporary stderr file cleanup.

No native Codex execution or simulated pass result was recorded when adding this checklist.
