# File selection and order

Use the installed `rules/file-eligibility.md` before systematic enumeration and `references/source-reading.md` before any TARGET operation. In full prepare the base order before Inventory; in fast prepare it once before Discovery, using the same fixed mechanical pass. The validated base survives a content-search failure or a lost content queue. Each strategy has its own cursor. Discovery Inventory also applies eligibility, without content scoring.

## Inputs and boundaries

Use Bash for the inline blocks where available. TARGET, PACKAGE and RUN_DIR are canonical absolute directories. Validate all three, including physical path components. When no base is available a lexical page needs no RUN_DIR. For queued order, RUN_DIR must be newly created, empty, private, outside TARGET and PACKAGE, with no symlink or reparse redirects. Set umask 077 before creating it. In Git Bash translate absolute drive-letter paths with cygpath -u for shell operations. Quote every argument. Pass the original validated SCOPE roots as separate normalized TARGET-relative positional arguments (use . for the entire target). Reject empty, absolute, traversal, symlink/reparse, unsupported path encoding and ignore-excluded explicit roots before launch. Explicit native rg path arguments bypass ignore discovery; require the host’s ignore-aware membership result for a lone explicit root, or an authorized enclosing enumeration. Never infer ignore permission from its presence in an rg explicit-path result. Do not list ancestors or siblings to resolve a narrow scope. If an ignore or path boundary cannot be verified, defer that scope. Treat TARGET as stable. Never execute its files.

INCLUDE_TESTS is true, false or the internal omitted marker auto. Run the enumeration block first. The Python 3 standard library handles only filenames, binary prefixes and project metadata; rg lists names with local ignore rules. PRIVATE base.tsv is published only on success. A zero rg listing status or no-match status can represent empty scope. Enumeration errors mean unknown coverage. Keep the same host process on an early tool yield. Use a finite host deadline for enumeration and a separate 120-second scoring deadline. A base failure selects lexical enumeration.

```bash
set -eu
set -o pipefail
export LC_ALL=C MSYS2_ARG_CONV_EXCL="--path-separator="
cd -- "$TARGET"
policy="$PACKAGE/rules/file-eligibility.md"
IFS='|' read -r -a pruned <<< "$(awk -F '\t' '$1=="prune" {print $2}' "$policy")"
test "${#pruned[@]}" -gt 0
globs=()
for name in "${pruned[@]}"; do globs+=(--iglob "!**/$name/**"); done
py=$(command -v python3 || command -v python)
# Git Bash/MSYS must not rewrite Python source or TARGET-relative scope arguments.
# Translate only the two actual absolute filesystem arguments for native Python.
py_policy="$policy"
py_work="${RUN_DIR:-.}"
case "$(uname -s)" in
  MINGW*|MSYS*) py_policy=$(cygpath -w "$py_policy"); py_work=$(cygpath -w "$py_work");;
esac
# Validate lexical membership before any path lookup, then physical components
# from the root outward. A symlink or Windows reparse point rejects the root.
MSYS2_ARG_CONV_EXCL='*' "$py" -I -c 'import os, re, stat, sys
from pathlib import Path, PurePosixPath
for raw in sys.argv[1:]:
    p = PurePosixPath(raw)
    if not raw or str(p) != raw or p.is_absolute() or ".." in p.parts or any(ord(ch) < 32 or ord(ch) == 92 for ch in raw) or (len(raw) >= 2 and raw[0].isascii() and raw[0].isalpha() and raw[1] == ":"):
        sys.exit(2)
    for part in reversed((Path(p), *Path(p).parents)):
        info = os.lstat(part)
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            sys.exit(2)' "$@"
roots=()
for root in "$@"; do
  skip=false
  lower=$(printf '%s' "/$root/" | tr '[:upper:]' '[:lower:]')
  for name in "${pruned[@]}"; do
    case "$lower" in *"/$name/"*) skip=true; break;; esac
  done
  # An explicit file bypasses rg ignores. Drop roots already covered by an
  # authorized directory, preserving the original selections for test overrides.
  for parent in "$@"; do
    if test "$parent" != "$root" && test -d "$parent"; then
      if test "$parent" = .; then skip=true; fi
      case "$root/" in "$parent/"*) skip=true;; esac
    fi
  done
  if test "$skip" = false; then roots+=("$root"); fi
done
list_scope() {
  if test "${#roots[@]}" -gt 0; then
    rg --no-config --hidden --no-ignore-global --no-ignore-parent --no-require-git --path-separator=/ \
      "${globs[@]}" --files --null -- "${roots[@]}" || { rc=$?; test "$rc" = 1; }
  fi
}
list_scope | MSYS2_ARG_CONV_EXCL='*' "$py" -I -c "$(cat <<'PY'
import codecs, os, re, sys, xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
policy, work = map(Path, sys.argv[1:3])
option = sys.argv[3]
if option not in ("true", "false", "auto"):
    raise ValueError("invalid test selection")
roots = [PurePosixPath(s) for s in sys.argv[4:]]
table = policy.read_text(encoding="utf-8").split("```tsv\n", 1)[1].split("\n```", 1)[0]
rules = [(key, re.compile(pattern, re.I)) for key, pattern in
         (row.split("\t") for row in table.splitlines()) if key != "prune"]
def matches(key, path):
    return any(rx.search(str(path)) for k, rx in rules if k == key)
def project_is_test(path):
    try:
        tree = ET.parse(path)
    except (OSError, ET.ParseError):
        return False
    root = tree.getroot()
    flags, sdk = set(), False
    for group in root:
        if group.get("Condition"):
            continue
        for item in group:
            if item.get("Condition"):
                continue
            tag = item.tag.split("}")[-1]
            if group.tag.split("}")[-1] == "PropertyGroup" and tag == "IsTestProject":
                flags.add((item.text or "").strip().lower())
            if (group.tag.split("}")[-1] == "ItemGroup" and tag == "PackageReference"
                    and item.get("Include", "").lower() == "microsoft.net.test.sdk"):
                sdk = True
    return (sdk or flags == {"true"}) and not (flags - {"true"})

paths = sorted({PurePosixPath(b.decode("utf-8")) for b in sys.stdin.buffer.read().split(b"\0") if b}, key=str)
types, owners, test_projects = {}, {}, set()
for p in paths:
    if p.is_absolute() or ".." in p.parts or any(ord(ch) < 32 or ord(ch) == 92 for ch in str(p)) or not any(p == r or r in p.parents for r in roots):
        raise ValueError("unrepresentable or out-of-scope path")
    if matches("exclude", p):
        continue
    file = Path(p)
    if any(x.is_symlink() or getattr(x, "is_junction", lambda: False)() for x in reversed((file, *file.parents))):
        continue
    priority = next((int(k) for k, rx in rules if k.isdigit() and rx.search(str(p))), 0)
    if not priority or not file.is_file():
        continue
    types[p] = priority
    if matches("project", p):
        test = bool(matches("testdir", p) or matches("testfile", p) or project_is_test(file))
        owners.setdefault(p.parent, []).append(test)
        if test:
            test_projects.add(p)
def is_test(p):
    if p in test_projects or matches("testdir", p) or matches("testfile", p):
        return True
    return next((all(owners[d]) for d in (p, *p.parents) if d in owners), False)
selected = [r for r in roots if is_test(r)]
eligible = {}
excluded_tests = 0
for p, priority in types.items():
    selected_test = option == "auto" and any(p == r or r in p.parents for r in selected)
    if is_test(p) and option != "true" and not selected_test:
        excluded_tests += 1
        continue
    with Path(p).open("rb") as stream:
        prefix = stream.read(8192)
    if prefix.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        try:
            prefix = codecs.getincrementaldecoder("utf-16")().decode(prefix).encode("utf-8")
        except UnicodeError:
            continue
    if b"\0" not in prefix:
        eligible[p] = priority
if os.environ.get("SELECTION_OUTPUT") == "lexical":
    after, size = os.environ.get("AFTER", ""), int(os.environ.get("PAGE_SIZE", "25"))
    if not 1 <= size <= 25:
        raise ValueError("invalid page size")
    page = [str(p) for p in paths if p in eligible and str(p) > after][:size]
    for name in page:
        sys.stdout.buffer.write(name.encode("utf-8") + b"\n")
else:
    with (work/"base.part").open("w", encoding="utf-8", newline="\n") as out:
        for p in sorted(eligible, key=lambda p: (-eligible[p], str(p))):
            out.write(f"0\t{eligible[p]}\t{p}\n")
    os.replace(work/"base.part", work/"base.tsv")
    print("BASE", len(eligible), "DISCOVERED", len(paths), "EXCLUDED_TEST", excluded_tests,
          "EXCLUDED_TEST_PROJECTS", len(test_projects-eligible.keys()), "EXCLUDED_OTHER", len(paths)-len(eligible)-excluded_tests)
PY
)" "$py_policy" "$py_work" "$INCLUDE_TESTS" "$@"
```

Discovered counts unique names from the authorized ignore-aware enumeration, including hard exclusions it returned. Totals exclude pruned or ignored paths never enumerated. Unknown/inaccessible entries must be disclosed. Explicit test-file selection overrides the default only in that scope. At a mixed directory, ambiguity preserves ordinary files. An implicit whole TARGET that contains several projects does not opt all test projects in. If TARGET itself is a known test project, distinguish an *explicit test SCOPE* from implicit SCOPE=. For implicit scope use false when the public option was omitted; otherwise use auto for explicit scope.

## Content search

Run the following separate composition only after successful base publication. It scans only paths in the base file. Standard input to rg is never TARGET code. Successful publication needs the verified base count and exactly one output row per base path. Use timeout or gtimeout with a two-second kill grace. A missing dependency, timeout, nonzero exit, malformed output or short page discards all content scores. Keep the untouched base file. Do not use partial score records. If the base also cannot be used, switch to lexical.

```bash
set -eu
cd -- "$TARGET"
export LC_ALL=C MSYS2_ARG_CONV_EXCL="--path-separator="
deadline=$(command -v timeout || command -v gtimeout)
"$deadline" -k 2 120 bash -s -- "$PACKAGE" "$RUN_DIR" <<'SCORE'
set -euo pipefail
pkg=$1
work=$2
tab=$(printf '\t')
awk '/^```tsv$/ {inside=1; next} /^```$/ {inside=0} inside' "$pkg/rules/file-priority-signals.md" > "$work/signals"
test -s "$work/signals"
cut -f3- "$work/base.tsv" | tr '\n' '\0' > "$work/eligible"
: > "$work/weights"
if test -s "$work/eligible"; then
  while IFS="$tab" read -r id weight category pattern; do
    xargs -0 -n 128 bash -c '
      pattern=$1; shift
      rg --no-config --no-follow --files-with-matches --path-separator=/ -e "$pattern" -- "$@" ||
        { rc=$?; test "$rc" = 1; }
    ' bash "$pattern" < "$work/eligible" | awk -v w="$weight" -v c="$category" '{print w "\t" $0 "\t" c}' >> "$work/weights"
  done < "$work/signals"
fi
awk -F '\t' 'FILENAME == ARGV[1] {rank[$3]=$2; next}
  !($2 in rank) {invalid=1; exit 1} {score[$2]+=$1}
  END {if (!invalid) for (p in rank) printf "%d\t%s\t%s\n", score[p],rank[p],p}' \
  "$work/base.tsv" "$work/weights" | sort -t "$tab" -k1,1nr -k2,2nr -k3,3 > "$work/content.part"
test "$(wc -l < "$work/content.part")" -eq "$(wc -l < "$work/base.tsv")"
mv -- "$work/content.part" "$work/content.tsv"
# Optional categories for fast-mode metadata; scores and queue schema remain unchanged.
# Emit only path and dictionary category, never source text or matches.
cut -f2,3 "$work/weights" | LC_ALL=C sort -u > "$work/categories.part"
mv -- "$work/categories.part" "$work/categories.tsv"
printf 'READY content_priority %d\n' "$(wc -l < "$work/content.tsv")"
SCORE
```

## Pages, transitions and cleanup

For fast mode only, after successful content scoring, Root may look up the dictionary categories in categories.tsv for the currently assigned authorized paths (path TAB category, sorted unique). Use exact whole-field path matching with ordinary bounded metadata operations, never interpolate paths as patterns or commands. Return only categories for that package. If absent or invalid, omit hints, not files. Ignore this metadata on any scoring failure or fallback. Do not rerun searches to reconstruct hints.

ORDER content_priority uses content.tsv; ORDER file_type_priority uses base.tsv. Both have ContentScore TAB FileTypePriority TAB RelativePath. The queue is immutable within its strategy. Keep QUEUE_COUNT and a numeric QUEUE_AFTER starting at zero. Verify increasing positions, expected length min(page size, remaining), score, type and authorized path. Never accept a short page as exhaustion. Use at most 25 rows (smaller for a host response limit). Inventory may use the eligible set in lexical filename order and independently accounts its source work. Map never changes file order.

```sh
awk -F '\t' -v after="$QUEUE_AFTER" -v size="$PAGE_SIZE" 'NR > after && NR <= after+size {print NR "\t" $0}' "$QUEUE_FILE"
```

In fast Root reads these pages directly, retains assigned intervals and a queue cursor, and on fallback re-enumerates while excluding only accepted or active intervals and valid fast history. No Scheduler or SEC checks are involved. The following POSITION rule is V1 only.

Root retains the accepted plan POSITION until all its groups are complete or explicitly deferred; it then advances QUEUE_AFTER without another Scheduler call for that file. On transition content_priority → file_type_priority → lexical, release any finished plan, preserve unfinished groups as deferred and discard old cursors; restart from the beginning with a fresh Scheduler. Never replan an active accepted file merely to obtain its next group. Preserve accepted findings, accessible completed checks, pending/deferred work and spent budgets. Skip only exact validated receipts. When the base is intact but ordered storage cannot be published, lexical pages can be read directly:

```sh
set -o pipefail
cut -f3- "$BASE_FILE" | LC_ALL=C sort | LC_ALL=C awk -v after="$AFTER" -v size="$PAGE_SIZE" '("x" $0) > ("x" after) && n++ < size {print}'
```

If no readable base exists, run the eligibility block above with SELECTION_OUTPUT=lexical, AFTER and PAGE_SIZE (maximum 25). It streams listing input, emits only a bounded lexical page and writes no queue. For base creation, unset SELECTION_OUTPUT. Accept a base or lexical page only on status zero from the entire pipeline; a listing error invalidates even a syntactically valid partial result. If the host lacks these tools, enumerate names in bounded lexical pages using available native ignore-aware host operations, apply the exact installed eligibility table mechanically (same metadata and test-selection semantics), and keep AFTER as the last actually enumerated path. Never use an unfiltered list or claim exhaustion when the host cannot establish membership, ignore rules or eligible types. Defer only affected paths if possible and report the limitation. No new runtime, tool installation, user confirmation or retry of failed priority strategies.

Report test selection, chosen order, fallback cause and known counts. Queue rows, context and preliminary work confer zero SEC coverage. Delete only the validated private directory created for this run on every normal exit (including goal, budget, fallback and partial results). Report cleanup failure without discarding evidence. No queue reuse, source fragments, matched values or secrets in temporary output. Suppress raw search diagnostics in the host and report the failing stage/status.

After verifying RUN_DIR is still this run's own original physical directory outside TARGET and PACKAGE, remove only the known intermediate files and the now-empty directory. An unexpected entry makes cleanup fail visibly.

```bash
set -eu
case "$RUN_DIR" in /|"") exit 2;; /*|[A-Za-z]:/*) ;; *) exit 2;; esac
case "$RUN_DIR/" in "$TARGET/"*|"$PACKAGE/"*) exit 2;; esac
test -d "$RUN_DIR"
test ! -L "$RUN_DIR"
for item in signals eligible weights content.part content.tsv categories.part categories.tsv base.part base.tsv; do
  rm -f -- "$RUN_DIR/$item"
done
rmdir -- "$RUN_DIR"
```
