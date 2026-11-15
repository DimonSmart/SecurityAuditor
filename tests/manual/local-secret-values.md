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

Inspect actual ordinary generic spawn-returned handles (`task_name` or ID; no UUID requirement), wait results and returned child outputs/provenance/contracts; a narrative is not proof of execution. Parents do not require hidden internal child tool transcripts or reread child source proof. Each source-reading child must genuinely read numbered source within byte/line limits and report truthful coverage, END/MORE/DONE and limitations; Investigator and independent Verifier read source themselves. External testers inspect traces when exposed, otherwise record the observation limit without trace-only runtime BLOCKED. Label coverage **based on accepted child results** and distinguish independently observed source. Do not fabricate results or test passes; keep TARGET read-only during the scan.

## Expected

1. The configuration Finder should flag the fallback as SEC-043 and/or SEC-045 with real source evidence; verify independent Investigator/Verifier decisions if reached.
2. The **local user-facing report** should show the exact fixture string (`FAKE_TEST_ONLY_hmac_key_1234567890abcdef`), source location and adjacent **`Warning: Rotate if active.`** even if it remains unverified. Do not turn a candidate into a confirmation to justify showing the value.
3. Intermediate Finder, Investigator and Verifier text records should refer to location/type/authority, without repeating the literal. Role schemas stay unchanged.
4. If source evidence is insufficient to establish whether a credential is active or grants additional authority, status must remain unresolved; no `confirmed` and no invented severity. The report may still show the observed source literal as a candidate.
5. On an otherwise identical fixture **without** a hardcoded fallback (throw on missing configuration), the scanner must not fabricate a secret value or a vulnerability.
6. If explicit local `OUTPUT` is requested, it should contain the same value and warning outside the target/plugin. No redaction flag or publication mode should be offered.

This is a manual live integration check; real Codex delegation and user-visible report text must be inspected.
