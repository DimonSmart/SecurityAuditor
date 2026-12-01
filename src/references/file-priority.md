# Fixed file priority for full audits

Root runs this once before Inventory in every MODE=full run, including stateless,
FullScan and IncrementalScan. Smoke and discovery skip it. The input dictionary is
`rules/file-priority-signals.md`. Read the installed files from this package.

## Preparation and boundary

Use the canonical TARGET and the original validated SCOPE roots. Treat the target
as stable for this run. No source freshness, modification tracking or hashes.
Create a private temporary directory with ordinary host operations in a permitted
location outside TARGET and the installed package. Pass its canonical absolute
path. The directory must be new, empty, owned by this run and free of symlinks.
If it cannot be created without user intervention, use lexical order immediately.

The supported recipe uses bash, rg, jq, awk, sort and timeout (or gtimeout with the
same options). Check that they exist before starting. On a host lacking these
commands, including a shell without bash, use lexical order. Do not install tools,
write an executable helper or ask the user to configure anything for this step.

Validate each SCOPE root before invocation, including physical membership and
symlink resolution. Pass it as a separate quoted argument relative to TARGET.
The recipe never follows symlinks. Scope roots that themselves traverse a symlink
use the lexical fallback. Ignore rules inside the search scope and the explicit
generated/binary exclusions below apply to enumeration and matching alike.
Explicitly selected paths must also obey those exclusions. Keep uncertain source
files eligible. Scheduler applies the same eligibility policy when using fallback.

The host executes the following composition **inline**, with the four kinds of
arguments supplied as data. Replace only the example argument paths. The 120-second
limit covers enumeration, every search, aggregation and publication, with a
2-second forced-kill grace. A tool call yielding while a process runs is not this
time limit. The limit starts when the command is launched; model reasoning,
instruction loading and command preparation do not consume it. If the host tool
yields early, wait for that same process with bounded polling calls rather than
restarting it or treating the yield as a timeout. Do not rely on the host tool's
default timeout. Use the actual process exit status to decide success. No retry.

```bash
# Run from any host directory. All trailing paths are supplied as quoted data.
timeout -k 2 120 bash -c '
set -euo pipefail
export LC_ALL=C
scan_target=$1
scan_dictionary=$2
scan_work=$3
shift 3
cd "$scan_target"
scan_flags=(--no-config --hidden --no-ignore-parent --no-ignore-global --path-separator /
  -g "!**/{.git,.hg,.svn,bin,obj,node_modules,vendor,dist,build,coverage,.next,.venv,venv,target}/**"
  -g "!*.{dll,exe,pdb,so,dylib,png,jpg,jpeg,gif,ico,pdf,zip,gz,7z,woff,woff2,mp3,mp4}")
rg "${scan_flags[@]}" --files --null -- "$@" > "$scan_work/files.nul" || {
  scan_status=$?
  test "$scan_status" -eq 1 || exit "$scan_status"
}
jq -Rs '\''split("\u0000") | map(select(length > 0) | ltrimstr("./")) |
  if all(.[]; test("[\\x00-\\x1f\\\\]") | not)
  then unique else error("unsupported path encoding") end'\'' \
  "$scan_work/files.nul" > "$scan_work/files.json"
jq -r '\''.[]'\'' "$scan_work/files.json" > "$scan_work/files.txt"
while IFS= read -r scan_path; do
  test -f "$scan_path" && test ! -L "$scan_path" || exit 1
done < "$scan_work/files.txt"
awk '\''/^```tsv$/ {inside=1; next} /^```$/ {inside=0} inside'\'' \
  "$scan_dictionary" > "$scan_work/signals.tsv"
test -s "$scan_work/signals.tsv"
jq -r '\''.[] | "0\t" + .'\'' "$scan_work/files.json" > "$scan_work/scores.tsv"
while IFS="$(printf "\t")" read -r scan_id scan_weight scan_category scan_pattern; do
  rg "${scan_flags[@]}" --files-with-matches --null -e "$scan_pattern" -- "$@" \
    > "$scan_work/hits.nul" || {
      scan_status=$?
      test "$scan_status" -eq 1 || exit "$scan_status"
    }
  jq -rRs --arg weight "$scan_weight" --slurpfile files "$scan_work/files.json" '\''
    split("\u0000") | map(select(length > 0) | ltrimstr("./")) | unique |
    if (. - $files[0] | length) == 0
    then .[] | $weight + "\t" + . else error("unlisted match path") end'\'' \
    "$scan_work/hits.nul" >> "$scan_work/scores.tsv"
done < "$scan_work/signals.tsv"
awk -F "\t" '\''{score[$2]+=$1} END {for (path in score) printf "%d\t%s\n", score[path], path}'\'' \
  "$scan_work/scores.tsv" | sort -t "$(printf "\t")" -k1,1nr -k2,2 > "$scan_work/queue.part"
scan_count=$(jq length "$scan_work/files.json")
test "$(wc -l < "$scan_work/queue.part" | tr -d " ")" -eq "$scan_count"
mv "$scan_work/queue.part" "$scan_work/queue.tsv"
printf "READY %s\n" "$scan_count"
' bash "/canonical/target" "/installed/package/rules/file-priority-signals.md" "/private/run-directory" "scope/root" 2>/dev/null
```

Queue acceptance requires exit status zero and `READY N`. Empty SCOPE is READY 0.
Enumeration or search status 1 means no matches; status 2 or any other failure
rejects the entire priority pass. Accept no partially produced queue. Numeric
weights and unique IDs are checked by package validation. The installed dictionary
is trusted package data. Source bytes and matched values never leave rg through
stdout, stderr or temporary files. Internal arrays contain filenames only.

## Immutable queue and pages

The UTF-8 queue contains exactly `score<TAB>TARGET-relative-path` per line,
descending integer score, then C-locale lexical path order. Each file occurs once,
including every zero-score file. A row is a candidate for scheduling, not coverage.
The same queue is used throughout this run. Inventory/Map never reorder it. They
may guide applicable check ordering inside the selected file. All goal filters still apply.

Root retains QUEUE_FILE (absolute), QUEUE_COUNT and a numeric QUEUE_AFTER cursor,
initially zero. A page is at most 25 rows. Row numbers are one-based positions.
For example, the following host read outputs only positions, scores and paths.

```sh
awk -F '\t' -v after=0 'NR > after && NR <= after+25 {printf "%d\t%s\t%s\n", NR, $1, $2}' "/private/run-directory/queue.tsv"
```

Scheduler checks row positions, nonnegative scores and SCOPE membership. A page
must contain exactly min(25, QUEUE_COUNT-QUEUE_AFTER) rows. An empty or short page
before the recorded end is a queue failure. Use a smaller page if required by the
host response limit, preserving its exact expected length. Never load all rows
into model context. Root retains the accepted plan POSITION until all its groups are complete or
explicitly deferred; it then advances QUEUE_AFTER without another Scheduler call
for that file. Queue positions and lexical AFTER are
separate cursor types; never convert one into the other.

## One-way fallback and lifecycle

On any missing tool, disallowed temporary path, timeout, nonzero process status,
invalid output or queue-read failure, set ORDER lexical for the rest of the run.
Discard queue cursors and restart lexical enumeration at the start of SCOPE,
with no active file plan and no AFTER. Preserve accepted findings, counts, deferred work
and any accessible completed-check information. Valid IncrementalScan receipts
still apply. Other accepted completed checks may be skipped only when Root can
supply their actual matching current-run evidence. When those records are not
available, revisiting files is allowed and charged to the normal scan budgets.
Do not treat that single fallback restart as a failed-task retry. The ordinary
per-assignment retry limits still apply. Do not rebuild the queue in this run.

Root reports priority=ready|fallback, the reason for fallback if any, and possible
revisited work. Preliminary search consumes its own wall-clock allowance and no
Finder, Inventory or Investigation credit. It never advances audit coverage.
Retain temporary files only for this run, remove only this run-owned directory
when finishing, and report cleanup failure without blocking the audit. No queue
reuse or recovery between runs. History behavior remains as specified separately.
