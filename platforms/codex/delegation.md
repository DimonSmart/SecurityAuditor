# Codex native delegation

1. Spawn the default generic agent in a fresh context. Set `fork_turns: "none"` when supported. Pass its installed role Skill by absolute path and the bounded assignment. If spawn accepts `message` or `items`, use only `message` for a text assignment and omit `items`. Bind the exact returned task name or ID to that assignment.
2. Wait on that handle. A wait timeout or `running` status means the same child is still pending. Continue waiting for it while the host reports it is live. A timeout uses no retry or additional budget. An explicit error, lost handle, host deadline or user stop follows the shared failure and stop rules.
3. Once the child has finished, record its result and validate it. When the host offers a close or release operation, release the finished handle after retaining any required evidence or accessible page references. If the host reports capacity is full, first collect finished children and wait for an active child owned by this parent. A pending child is never replaced solely to obtain a free slot.

Use the native interface that is actually available. A missing required tool or result blocks the assigned task. Preserve accepted progress and continue other available work. For shell reads use ordinary permissions and omit `sandbox_permissions` and `justification`.
