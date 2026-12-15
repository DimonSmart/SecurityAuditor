# Bounded read-only source tools

Load this installed reference before any TARGET path operation. It applies to Root metadata and every source-reading child. Triage gets complete assigned source text into its own fresh context under the whole-file limits. In the standard native workflow Root supplies IDs, paths and validated byte counts and the Triage child reads the files; a controlled isolated test may attach complete source text directly. These are host-native tool recipes, not scripts to install or execute from TARGET. Child results remain bound to real native handles; parents do not need internal child transcripts.

Universal Discovery uses the effective limits in `references/execution-profiles.md` instead of the 100-line/8 KiB/10-call constants below. Triage uses its separate fixed whole-file byte limits. Root uses reliable physical metadata for every accepted primary interval.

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

## Triage size and encoding preflight

After the path gate, determine raw file bytes with a metadata-only operation such as `wc -c < "$path"`. Strictly validate UTF-8 without displaying file contents, for example `iconv -f UTF-8 -t UTF-8 < "$path" > /dev/null`; if the host lacks a reliable strict validator or reports an error, bypass Triage and route the file to Discovery. Do not treat replacement-decoded text as valid input. The metadata pass is allowed before source display and never writes to the target.

Use the measured raw bytes for deterministic joint batch packing. After the batch is fixed, Root passes the assigned IDs, exact TARGET-relative paths, byte counts and validated TARGET/SCOPE to a fresh native Triage child. In the standard workflow Triage reads each assigned file with a complete read-only full-file operation, with no line numbering, slicing, sampling or ellipsis, so the complete source text is present in the Triage context without a large parent-to-child copy. A controlled isolated test may supply the same complete text directly. A file read may be up to 16,384 bytes even when one physical line exceeds the ordinary 8 KiB response bound. The child confirms EOF, strict UTF-8 decoding and the exact UTF-8 byte count before classification; line length or task-payload size alone is not a bypass reason. If the child's actual read is truncated, rejected or fails integrity checks, it returns Y for the affected file and Root routes that file to Discovery. Do not enforce the raw-byte cap using rendered-output estimates.

## Mechanical priority exception

Before Triage, Root performs the fixed host-tool pass in
`references/file-priority.md`. The path gate and read-only boundary still apply.
Aggregate searches may inspect more than 40 matches or 25 paths internally, but
emit only strategy/count status to Root and at most 25 path/score rows per Root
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

Discovery and other source-reading roles use physical EOF to validate their assigned ranges. Root checks returned EOF as coordinate metadata without re-reading substantive proof. A conflicting EOF invalidates affected completion; never choose the smaller count or reinterpret a source cursor to hide the conflict.

## Shared local operation limits

There is no general source-byte budget option. Security Triage alone has the fixed cumulative byte limits defined in `references/root-v2-workflow.md` and `rules/security-triage-sec-map.md`.

For source work use these limits:

| Operation | Limit |
| --- | ---: |
| File enumeration result | 25 paths per call |
| Source search | 40 matches per call |
| Source read | 100 numbered physical lines per call |
| Source-bearing tool response | 8 KiB rendered UTF-8 per ordinary call; full-file Triage read may reach the joint 16 KiB raw-source batch cap |
| Source read + search calls by one fresh terminal source-reading agent | 10 total |

The 10-call allowance applies to all primary and in-SCOPE CONTEXT/dependency reads within one fresh terminal source-reading agent. A source read/search invocation consumes one call even when denied, truncated or otherwise unusable. Filename-only enumeration, file size/physical-line metadata and reads of installed SecurityAuditor instructions do **not** consume the 10 source calls. Triage is a whole-file exception to the ordinary 100-line, 8 KiB response and 10-call limits: after deterministic joint batch packing, the fresh Triage child reads at most four assigned UTF-8 files and 16,384 source bytes total, with every file at most 16,384 bytes. The complete file text enters that child's context before it classifies. A whole-file Triage read may contain one physical line longer than 8 KiB. Confirm output integrity and exact UTF-8 byte counts; if the host truncates or cannot validate the complete text, route that file to Discovery as Y.

The 8 KiB limit is per response, not cumulative. Number prefixes, separators and newlines count toward rendered output. Prefer a smaller slice/search when the host cannot guarantee the response size. Never use output-token truncation as the enforcement mechanism: an actually truncated response is incomplete and earns no coverage beyond source lines that are definitely present and validated.

For a numbered read, validate the requested range first and render at most 100 physical lines and at most 8192 UTF-8 bytes. Example:

```powershell
$sourceLines = [IO.File]::ReadAllLines($path)
if ($first -lt 1 -or $last -lt $first -or $last -gt $sourceLines.Length -or ($last - $first + 1) -gt 100) { throw 'Invalid physical slice' }
$rendered = (($first..$last | ForEach-Object { '{0}: {1}' -f $_, $sourceLines[$_ - 1] }) -join [Environment]::NewLine) + [Environment]::NewLine
if ([Text.Encoding]::UTF8.GetByteCount($rendered) -gt 8192) { throw 'Reduce the slice before displaying source' }
[Console]::Write($rendered)
```

A failed metadata/preflight calculation does not itself display source. If an ordinary source line cannot fit one 8 KiB response, report that exact unread line/limitation rather than advancing a cursor past it. Search snippets obey both the 40-match and 8 KiB limits; if their rendered size cannot be bounded, switch to a smaller search or numbered source slice. The whole-file Triage handoff described above is the only long-line exception.

## Exhaustion and continuation

Large results are split into bounded calls. A terminal source-reading agent that reaches 10 source read/search calls returns all validated results plus the first unverified range/candidate or a concise description of the unexamined area. Local exhaustion is not a reason to stop the audit. A parent may continue the remaining assignment in a fresh context, preserving only validated compact state and source references.

Only actually read and accounted primary lines advance source coverage. CONTEXT never closes another primary file. A partial result with useful progress should resume from that progress rather than repeat accepted work. If a no-progress attempt fails, the parent may retry it at most once when useful under `root-guardrails.md`; a fresh context does not reset that no-progress retry allowance.

## Result caps and completion

Triage reads every assigned file from first byte to physical EOF into its own task context. If any part is unreadable, omitted, truncated or cannot be decoded as UTF-8, that file is Y and routes to Discovery; no partial content is classified N. Other source readers keep accepted primary intervals only for numbered lines they definitely read and accounted for. Completion requires contiguous coverage through physical EOF, not merely currently planned slices or nonblank lines. A known unread suffix remains partial. Candidate decisions cannot fill uninspected source. Every child's source references, including evidence inside WHY/comments, must remain in SCOPE.

A tool's path/match/line/response cap is never proof that no additional results exist. When a result is truncated or a page/range is unfinished, preserve an explicit continuation rather than silently treating it as complete.
