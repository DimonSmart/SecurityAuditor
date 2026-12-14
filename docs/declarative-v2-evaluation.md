# Declarative V2 evaluation status

Baseline revision: c4f5fa1ea7bd4f0f284ea3ed31c89bca7d54d8b4. Experimental branch: feature/declarative-v2.

The implementation is declarative. Static packaging validation cannot measure audit speed, native concurrency, recall or precision. The development environment used for this PR has no installed or authenticated Codex/Claude native CLI, and cannot clone GitHub directly; repository modifications are through GitHub API. Therefore no measured V1 baseline or V2 native run is claimed. The theoretical 200-file example (3,400+ versus 40 initial-discovery calls) is illustrative only, excludes candidate review/verification and is not equal formal SEC coverage.

| Metric | V1 measured | V2 measured |
| --- | --- | --- |
| Total duration / first candidate / first confirmed | unavailable | unavailable |
| Agent launches by role / retries | unavailable | unavailable |
| Source read operations / bytes | unavailable | unavailable |
| Input/output/coordination tokens | unavailable | unavailable |
| Source coverage / unresolved candidates | unavailable | unavailable |
| Discovery recall / precision | unavailable | unavailable |
| Confirmation recall / precision | unavailable | unavailable |
| Scope violations / unverified confirmations / false coverage | not tested | not tested |

No performance or quality acceptance target has been demonstrated. See [native acceptance and comparison](../tests/manual/declarative-v2.md) and [fixture corpus](../tests/fixtures/declarative-v2/README.md). Do not replace the V1 default or mark native acceptance complete until real runs and the resulting report are recorded.
