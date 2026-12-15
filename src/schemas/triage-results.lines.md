# Security Triage result

Return plain UTF-8 text with exactly one row for each assigned file identifier and no other text. Do not include paths, SEC identifiers, explanations, confidence values, counters, headings, JSON or source excerpts.

Grammar:

```text
FILE_001 Y
FILE_002 N
```

`Y` means the file merits Universal Discovery under any of the 74 SEC checks or its risk is uncertain. `N` is allowed only when the complete file is clearly inert and no relevant threat is plausible. This is routing only: it is not a finding, verification result, security review, or evidence that the file is safe.
