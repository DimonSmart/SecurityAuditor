# Bounded read-only source tools

Load this installed reference before any TARGET path operation. It applies to Root metadata, Coordinator, Scheduler, File Scanner and every source-reading child. These are host-native tool recipes, not scripts to install or execute from TARGET. Child results remain bound to real native handles; parents do not need internal child transcripts.

For MODE=fast Discovery only, use the effective limits in `references/execution-profiles.md` instead of the 100-line/8 KiB/10-call constants below (including the numbered read preflight recipe). All other gates and roles retain the existing limits. Root uses the same physical metadata for all assigned intervals; no V1 per-SEC ledger in fast.

## Check the path before the operation

TARGET, not the host working directory or repository root, is the base of every
returned filename and source anchor. A tool may need an absolute path, but never
copy that tool path or a workspace-relative prefix into the result. For example,
with TARGET=/workspace/demos/app and PRIMARY_FILE=Program.cs, return Program.cs
and Program.cs:14, not demos/app/Program.cs. In FILE records echo the assigned
PRIMARY_FILE exactly. Check this before returning any result or child handoff.

Resolve the actual absolute TARGET and explicit SCOPE once. For **each** enumeration root, metadata path, search root and source/context file, check membership before invoking the tool. SCOPE may name a directory, file or explicit allowed paths. Use path-segment membership, not a string prefix: `src2` is not inside `src`. Reject traversal and symlink/reparse escapes. Use only allowed enumeration roots; do not enumerate the whole TARGET and filter afterward.

PRIMARY_FILE, CONTEXT, callers, global policy, Program.cs, startup and configuration all obey the same SCOPE. A relative tool path or a trusted parent's suggestion does not waive this check. A dependency outside SCOPE is unreadable for this task: report LIMIT/needs_context, preserve unknown controls, and do not confirm or refute a claim using that unseen dependency. Do not search parent directories, widen SCOPE or ask a sibling to do that read. Installed plugin instructions are outside TARGET and are loaded from the actual installed package, not searched for in TARGET.

Only eligible primary files earn systematic review. Excluded files may supply specific bounded context after the same SCOPE/path/ignore checks; context never creates a completion receipt. Read `rules/file-eligibility.md` for systematic selection.

## Mechanical priority exception

Before Inventory in full mode, or before Discovery in fast, Root may perform the fixed host-tool pass in
`references/file-priority.md`. The path gate and read-only boundary still apply.
Aggregate searches may inspect more than 40 matches or 25 paths internally, but
emit only strategy/count status to Root and at most 25 path/score rows per Scheduler
page. No source lines, matched values or secrets enter output or temporary files.
This mechanical pass has a bounded enumeration stage and a separate 120-second content-search allowance and earns no coverage.
The ordinary agent source-reading limits below remain in force for all other work.

## Physical line metadata

Physical line count includes **every empty line**, including consecutive empty lines, and a final line without a newline. An empty file has zero lines. Do not use `Measure-Object -Line`, `rg -n .`, nonblank-line counts or declaration counts for EOF. `wc -l` alone counts line breaks and is insufficient for an unterminated final line.

On PowerShell, after validating `$path` against TARGET/SCOPE, obtain metadata without displaying source:

```powershell
$sourceLines = [IO.File]::ReadAllLines($path)
"PHYSICAL_LINES=$($sourceLines.Length)"
"FILE_BYTES=$((Get-Item -LiteralPath $path).Length)"
```

`ReadAllLines` is a standard read-only host operation; no TARGET code runs. Retaining strings inside the host command for counting is not source displayed to the model. On another host use an equivalent physical-line reader that includes blank and unterminated lines. A tail line's length, last declaration, planned range end or printed metadata label does not independently establish EOF. If reliable metadata is unavailable, keep coverage partial.

Coordinator and File Scanner retain this physical EOF for their one current file. Root uses the same recipe to check Scanner's returned EOF as coordinate metadata, without rereading substantive proof. A conflicting EOF invalidates affected COMPLETE; never choose the smaller count or reinterpret a source cursor to hide the conflict.

## Shared local operation limits

There is **no cumulative source-byte budget or source-byte budget option**.

For source work use these limits:

| Operation | Limit |
| --- | ---: |
| File enumeration result | 25 paths per call |
| Source search | 40 matches per call |
| Source read | 100 numbered physical lines per call |
| Source-bearing tool response | 8 KiB rendered UTF-8 per call |
| Source read + search calls by one fresh terminal source-reading agent | 10 total |

The 10-call allowance applies to PRIMARY_FILE and all in-SCOPE CONTEXT/dependencies together. A source read/search invocation consumes one call even when it is denied, truncated or otherwise unusable. Filename-only enumeration, file size/physical-line metadata and reads of installed SecurityAuditor instructions do **not** consume the 10 source calls. Parents must not use a new child merely to reset a no-progress retry; a fresh child is appropriate when continuing genuine validated progress that exceeds one child's local context/operation allowance.

The 8 KiB limit is per response, not cumulative. Number prefixes, separators and newlines count toward rendered output. Prefer a smaller slice/search when the host cannot guarantee the response size. Never use output-token truncation as the enforcement mechanism: an actually truncated response is incomplete and earns no coverage beyond source lines that are definitely present and validated.

For a numbered read, validate the requested range first and render at most 100 physical lines and at most 8192 UTF-8 bytes. Example:

```powershell
$sourceLines = [IO.File]::ReadAllLines($path)
if ($first -lt 1 -or $last -lt $first -or $last -gt $sourceLines.Length -or ($last - $first + 1) -gt 100) { throw 'Invalid physical slice' }
$rendered = (($first..$last | ForEach-Object { '{0}: {1}' -f $_, $sourceLines[$_ - 1] }) -join [Environment]::NewLine) + [Environment]::NewLine
if ([Text.Encoding]::UTF8.GetByteCount($rendered) -gt 8192) { throw 'Reduce the slice before displaying source' }
[Console]::Write($rendered)
```

A failed metadata/preflight calculation does not itself display source. If a single source line cannot fit one 8 KiB response, report that exact unread line/limitation rather than advancing a cursor past it. Search snippets obey both the 40-match and 8 KiB limits; if their rendered size cannot be bounded, switch to a smaller search or numbered source slice.

## Exhaustion and continuation

Large results are split into bounded calls. A terminal source-reading agent that reaches 10 source read/search calls returns all validated results plus the first unverified range/candidate or a concise description of the unexamined area. Local exhaustion is not a reason to stop the audit. A parent may continue the remaining assignment in a fresh context, preserving only validated compact state and source references.

Only actually read and accounted primary lines advance source coverage. CONTEXT never closes another primary file. A partial result with useful progress should resume from that progress rather than repeat accepted work. If a no-progress attempt fails, the parent may retry it at most once when useful under `root-guardrails.md`; a fresh context does not reset that no-progress retry allowance.

## Result caps and completion

Inventory handles **one explicit file or one range of that file per child**. Stop at 25 E or 25 B before emitting more records; reserve room for L/MORE. MORE is the last physical line read **and fully accounted for**: every entry/boundary on or before that cursor has been returned or conservatively left unresolved. Read-ahead does not credit omitted observations. If a single line contains more observations than can fit, keep that line pending and explain the limit rather than skipping entries.

File Scanner keeps a short per-SEC ledger of actual assigned intervals and accepted DONE/ASSESSED results for its current PRIMARY_FILE. COMPLETE requires the union to cover physical 1..EOF contiguously, not merely all currently planned slices or all nonblank lines. A known suffix after the last assessed line remains PARTIAL even when every inspected action is harmless. Candidate not_issue/confirmed cannot fill uninspected source. Every child's source references, including evidence inside WHY/comments, must remain in SCOPE.

A tool's path/match/line/response cap is never proof that no additional results exist. When a result is truncated or a page/range is unfinished, preserve an explicit continuation rather than silently treating it as complete.
