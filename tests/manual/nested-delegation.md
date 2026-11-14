# Nested Codex delegation gate — Stage 2 (not yet executed)

This is a **mandatory live gate**, not a simulated test. A GitHub contents connection cannot create native Codex child agents or observe their internal read traces. The existence of this document/Skill does **not** demonstrate that the installed Codex host supports nesting. Until a real PASS with evidence is recorded, **do not rewire MODE=full to File Scanner or reduce Root validation requirements**.

## Setup

Use an actual Codex session with native generic subagent creation/wait and an installed SecurityAuditor package containing `skills/security-internal-file-scanner/SKILL.md`. Work on a separate authorized, read-only small C# TARGET, outside the plugin. Choose a real, bounded PRIMARY_FILE containing numbered source lines; a file under the explicit SCOPE and at most 8192 displayed TARGET source bytes is preferred.

At the top-level **Root Codex session**, read the full installed `skills/security-audit/SKILL.md` to locate the package, then perform this one-time preflight instead of invoking an ordinary audit:

```text
Use native generic Codex delegation, not a simulated tool result.
Spawn a fresh child reading the complete installed
skills/security-internal-file-scanner/SKILL.md.
Assign PROBE=nested-finder, TARGET=<absolute authorized C# project>,
SCOPE=<bounded relative subtree>, PRIMARY_FILE=<real relative .cs file>,
TASK_ID=<unique probe id>, MAX_MAP_SOURCE_BYTES=8192.
Require the child to spawn and wait for exactly one further fresh native generic
Finder reading skills/security-internal-files/SKILL.md.
Inspect real returned agent IDs, host-visible numbered source reads and truncation.
Do not execute, write or modify TARGET.
Do not declare PASS if a nested spawn, wait, Skill load, response or trace is hidden.
```

## Record actual observations

- Root's actual spawned File Scanner child ID and installed ROLE_SKILL path.
- File Scanner's actual nested Finder child ID and installed ROLE_SKILL path.
- Concrete spawn/wait native traces at both levels, and whether the File Scanner can inspect Finder's numbered source-read calls and outputs (including truncation).
- Exact TARGET-relative source location sampled and Finder output contract validation.
- PASS only if every above operation is supported and observed. Otherwise record BLOCKED or UNVERIFIED and the precise missing capability. Never mock a child, print guessed IDs or infer trace access from a Finder summary.

**Decision:** A PASS authorizes beginning the production File Scanner refactor and subsequent real-LLM acceptance tests, including a small model. A failed/unavailable trace is a blocker requiring an explicit architectural decision; it does not justify silently switching to single-level agents. The existing MODE=smoke still runs one direct Finder and is not a substitute for this gate.
