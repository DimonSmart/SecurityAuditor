# Bounded read-only source tools

Load this installed reference before any TARGET path operation. It applies to Root metadata, Coordinator, Scheduler, File Scanner and every source-reading child. These are host-native tool recipes, not scripts to install or execute from TARGET. Child results remain bound to real native handles; parents do not need internal child transcripts.

## Check the path before the operation

Resolve the actual absolute TARGET and explicit SCOPE once. For **each** enumeration root, metadata path, search root and source/context file, check membership before invoking the tool. SCOPE may name a directory, file or explicit allowed paths. Use path-segment membership, not a string prefix: `src2` is not inside `src`. Reject traversal and symlink/reparse escapes. Use only allowed enumeration roots; do not enumerate the whole TARGET and filter afterward.

PRIMARY_FILE, CONTEXT, callers, global policy, Program.cs, startup and configuration all obey the same SCOPE. A relative tool path or a trusted parent's suggestion does not waive this check. A dependency outside SCOPE is unreadable for this task: report LIMIT/needs_context, preserve unknown controls, and do not confirm or refute a claim using that unseen dependency. Do not search parent directories, widen SCOPE or ask a sibling to do that read. Installed plugin instructions are outside TARGET and are loaded from the actual installed package, not searched for in TARGET.

## Physical line metadata

Physical line count includes **every empty line**, including consecutive empty lines, and a final line without a newline. An empty file has zero lines. Do not use `Measure-Object -Line`, `rg -n .`, nonblank-line counts or declaration counts for EOF. `wc -l` alone counts line breaks and is insufficient for an unterminated final line.

On PowerShell, after validating `$path` against TARGET/SCOPE, obtain metadata without dumping source:

```powershell
$sourceLines = [IO.File]::ReadAllLines($path)
"PHYSICAL_LINES=$($sourceLines.Length)"
"FILE_BYTES=$((Get-Item -LiteralPath $path).Length)"
```

`ReadAllLines` is a standard read-only host operation; no TARGET code runs. Retaining strings inside the host command for counting is not source displayed to the model. On another host use an equivalent physical-line reader that includes blank and unterminated lines. A tail line's length, last declaration, planned range end or printed metadata label does not independently establish EOF. If reliable metadata is unavailable, keep coverage partial.

Coordinator and File Scanner retain this physical EOF for their one current file. Root uses the same recipe to check Scanner's returned EOF as coordinate metadata, without rereading substantive proof. A conflicting EOF invalidates affected COMPLETE; never choose the smaller count or reinterpret a source cursor to hide the conflict.

## Size source output before displaying it

`MAX_MAP_SOURCE_BYTES` defaults to8192 unless explicitly overridden; pass it unchanged to every source-reading child, including Investigator/Verifier/Inspector. Source byte budget is **cumulative per fresh child** across all source-bearing reads, search snippets, repeated ranges and in-SCOPE context. Installed instructions and filename/size/line-count-only metadata do not consume source bytes. Keep a run-local remaining-byte count; tool `max_output_tokens` is not a byte guard. No stored counters or helper scripts.

Before each source-bearing call, choose one small physical slice and compute its rendered UTF-8 byte cost inside the host without printing source. Both constraints must hold **before** source reaches the model: at most100 numbered physical lines (or40 source search matches), and rendered bytes no larger than the child's remaining cap. A large file is never one unrestricted `rg -n '^'`, `Get-Content`, `cat` or `nl` output. Search snippets need the same preflight; if their size cannot be bounded, use a numbered slice instead.

PowerShell example for one already path-validated slice; `$first`, `$last` and `$remainingBytes` are the task's actual positive bounds and remaining source credit, not defaults to copy blindly:

```powershell
$sourceLines = [IO.File]::ReadAllLines($path)
if ($first -lt 1 -or $last -lt $first -or $last -gt $sourceLines.Length -or ($last - $first + 1) -gt 100) { throw 'Invalid physical slice' }
$rendered = (($first..$last | ForEach-Object { '{0}: {1}' -f $_, $sourceLines[$_ - 1] }) -join [Environment]::NewLine) + [Environment]::NewLine
$renderedBytes = [Text.Encoding]::UTF8.GetByteCount($rendered)
if ($renderedBytes -gt $remainingBytes) { throw 'Reduce the slice before displaying source' }
"SOURCE_BYTES=$renderedBytes"
[Console]::Write($rendered)
```

The SOURCE_BYTES metadata line is not source; it exposes the measured rendered-source cost so the child can update its remaining credit without guessing. Charge the measured rendered bytes after a successful display; never reset credit between calls. A failed preflight prints no source and may be retried with a smaller slice. An actual truncated/denied read earns no completion; already displayed source still consumes credit. Do not truncate output as the way to enforce a cap: it loses physical coverage. If one source line cannot fit, report the unread line/limitation without emitting a false advancing cursor. Only actually read and accounted primary lines advance coverage; context never closes another primary file.

## Result caps and completion

Inventory handles **one explicit file or one range of that file per child**. File size fitting8192 bytes does not mean its E/B records fit the response cap. Stop at25 E or25 B before emitting more records; reserve room for L/MORE. MORE is the last physical line read **and fully accounted for**: every entry/boundary on or before that cursor has been returned or conservatively left unresolved. Read-ahead does not credit omitted observations. If a single line contains more observations than can fit, keep that line pending and explain the limit rather than skipping entries.

File Scanner keeps a short per-SEC ledger of actual assigned intervals and accepted DONE/ASSESSED results for its current PRIMARY_FILE. COMPLETE requires the union to cover physical1..EOF contiguously, not merely all currently planned slices or all nonblank lines. A known suffix after the last assessed line remains PARTIAL even when every inspected action is harmless. Candidate not_issue/confirmed cannot fill uninspected source. Every child's source references, including evidence inside WHY/comments, must remain in SCOPE.
