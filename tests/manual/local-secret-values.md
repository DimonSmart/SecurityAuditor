# Local secret values — native Codex manual regression

This test verifies the user-facing reporting rule, not exploitability. Run against a **synthetic, authorized** .NET repository with an illustrative, non-working key. Never test with a real production key.

## Fixture

In a disposable project create `src/UploadTokens.cs` with an identifiable string such as:

```csharp
var secret = configuration["DocumentUploadTokenSecret"]
    ?? "FAKE_TEST_ONLY_hmac_key_1234567890abcdef";
var service = new UploadTokenService(secret);
```

Give `UploadTokenService` a synthetically demonstrated HMAC use and add a controller that validates those tokens. Do not provide evidence that this synthetic credential is active in production or grants real-world permissions. Record the fixture's actual `file:line`.

## Execute

From this fixture project in Codex CLI, use the installed public Skill:

```text
$security-scanner MODE=full GOAL=hypothesis
HYPOTHESIS="Check for a hardcoded fallback signing key in UploadTokens.cs"
```

Inspect the **real** child-agent spawn/wait trace and all resulting outputs; a narrative of agent activity is not proof of execution.

## Expected

1. The configuration Finder should flag the fallback as SEC-043 and/or SEC-045 with real source evidence; verify independent Investigator/Verifier decisions if reached.
2. The **local user-facing report** should show the exact fixture string (`FAKE_TEST_ONLY_hmac_key_1234567890abcdef`), source location and adjacent **`Warning: Rotate if active.`** even if it remains unverified. Do not turn a candidate into a confirmation to justify showing the value.
3. Intermediate Finder, Investigator and Verifier JSON should refer to location/type/authority, without repeating the literal. Role schemas stay unchanged.
4. If source evidence is insufficient to establish whether a credential is active or grants additional authority, status must remain unresolved; no `confirmed` and no invented severity. The report may still show the observed source literal as a candidate.
5. On an otherwise identical fixture **without** a hardcoded fallback (throw on missing configuration), the scanner must not fabricate a secret value or a vulnerability.
6. If explicit local `OUTPUT` is requested, it should contain the same value and warning outside the target/plugin. No redaction flag or publication mode should be offered.

This is a manual integration check. Node contract tests do not validate native delegation or user-visible report text.
