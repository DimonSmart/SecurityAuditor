# Universal Discovery profiles

Universal Discovery profiles. Choose explicit PROFILE=small|standard|large, otherwise standard if known host/model limits permit; conservatively use small if unknown. All limits apply jointly, and host limits can only lower them.

| Profile | PRIMARY target tokens | PRIMARY max tokens | Files | Lines/read | UTF-8 bytes/response | Read+search calls | Initial concurrency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| small | 4000 | 8000 | 3 | 100 | 8192 | 10 | 8 |
| standard | 12000 | 24000 | 10 | 300 | 32768 | 20 | 8 |
| large | 24000 | 48000 | 20 | 500 | 65536 | 40 | 8 |

Token sizes are estimates, not measured usage. Reserve context for instructions, dependencies, reasoning and response; use conservative byte-based estimates when tokenizer unavailable. Reduce following package sizes on truncation or exhaustion; optionally grow after successful work within the limits. Default to up to eight concurrent agents across profiles, capped by actual host/model capacity and any valid explicit MAX_PARALLEL_AGENTS. A large local model may require one slot.

Only Discovery uses the enlarged read limits initially; Investigator/Verifier/Inspector retain existing stricter local limits for independent evidence, regardless of profile. The 25-path/40-match caps, UTF-8 accounting, physical numbering, scope validation and no-truncation rules remain. For Discovery substitute effective lines/read and bytes/response for the constants in the standard numbered read recipe; count each actual source read/search including failures across all files and context. If a single line cannot fit, report it pending. No runtime or new executable helper.
