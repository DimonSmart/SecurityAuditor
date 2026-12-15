"""Development-only black-box checks of the installed Markdown commands."""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASH = (str(Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe")
        if os.name == "nt" else shutil.which("bash"))


def exercise(package, sandbox):
    blocks = re.findall(r"^```(?:bash|sh)\n(.*?)^```$", (package / "references/file-priority.md")
                        .read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL)
    select, score, page, lexical_page, clean = blocks
    target = sandbox / "Проект with spaces"
    run = sandbox / "private run"
    target.mkdir()
    run.mkdir()

    def invoke(block, *scope, success=True, **options):
        env = dict(os.environ, TARGET=str(target), PACKAGE=str(package), RUN_DIR=str(run),
                   INCLUDE_TESTS="false", SELECTION_OUTPUT="", PAGE_SIZE="25", AFTER="")
        env.update(options)
        # Drive-letter absolute input is supplied to Git Bash on Windows.
        prelude = ('for key in TARGET PACKAGE RUN_DIR QUEUE_FILE BASE_FILE; do '
                   'if test -n "${!key}"; then export "$key=$(cygpath -u "${!key}")"; fi; done\n'
                   if os.name == "nt" else "")
        result = subprocess.run([BASH, "-c", prelude + block, "selection", *scope],
                                env=env, capture_output=True, encoding="utf-8", timeout=150)
        assert (result.returncode == 0) == success, (result.returncode, result.stderr)
        return result.stdout.splitlines()

    def write(name, value=""):
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    def rows(name):
        return [tuple(line.split("\t")) for line in (run / name).read_text(encoding="utf-8").splitlines()]

    production = {"A.cs": "100", "LatestStatus.cs": "100", "Testament.cs": "100",
                  "Два слова.cs": "100", "appsettings.json": "80", "Dockerfile": "80",
                  ".github/workflows/build.yml": "80", "package.json": "70", "db.sql": "90",
                  "legacy.ps1": "90", "UI.razor": "100", "Pro/src.cs": "100", "Pro/App.csproj": "70"}
    production.update({f"many/p{i:02}.go": "100" for i in range(52)})
    for name in production:
        write(name)
    (target/"legacy.ps1").write_bytes("Write-Output ok".encode("utf-16"))
    write("Два слова.cs", "Process.Start ProcessStartInfo Process.Start")
    write("appsettings.json", "Process.Start")
    write("package.json", "FromSqlRaw SqlCommand")
    write("Pro/App.csproj", "<Project><!-- <IsTestProject>true</IsTestProject> --></Project>")
    tests = ["tests/unit.cs", "a.spec.ts", "Opaque/App.csproj", "Opaque/code.cs",
             "Other/Mod.csproj", "Other/code.cs", "Named.Tests/X.cs"]
    for name in tests:
        write(name)
    write("Opaque/App.csproj", "<Project><PropertyGroup><IsTestProject>true</IsTestProject></PropertyGroup></Project>")
    write("Other/Mod.csproj", '<Project><ItemGroup><PackageReference Include="Microsoft.NET.Test.Sdk"/></ItemGroup></Project>')
    for name in ["README.md", "AGENTS.md", "skills/example/SKILL.md", "docs/manual.html",
                 "obj/x.cs", "cache.g.cs", "ignored.cs", ".agents/skills/x/logic.py", "image.png"]:
        write(name)
    write(".ignore", "ignored.cs\n")
    (target/"binary.cs").write_bytes(b"\0binary")
    outside = sandbox / "outside"
    outside.mkdir()
    (outside/"outside.cs").touch()
    try:
        (target/"linked").symlink_to(outside, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(["cmd", "/c", "mklink", "/J", str(target/"linked"), str(outside)], check=True)

    def verify_set(roots, expected, option="false"):
        status = invoke(select, *roots, INCLUDE_TESTS=option)
        assert status[0].startswith(f"BASE {len(expected)} "), status
        base = rows("base.tsv")
        assert len(base) == len(expected) and {r[2] for r in base} == set(expected)
        assert all(r[0] == "0" for r in base)
        assert base == sorted(base, key=lambda r: (-int(r[1]), r[2]))

    verify_set([".", "ignored.cs"], production)
    assert invoke(score, str(package), str(run)) == [f"READY content_priority {len(production)}"]
    queue = rows("content.tsv")
    expected = {"package.json": "15", "appsettings.json": "10", "Два слова.cs": "10"}
    assert len(queue) == len(production)
    assert {p: (s, t) for s, t, p in queue} == {
        p: (expected.get(p, "0"), t) for p, t in production.items()}
    assert queue == sorted(queue, key=lambda r: (-int(r[0]), -int(r[1]), r[2]))
    pages = []
    for pos in range(0, len(queue), 25):
        lines = invoke(page, QUEUE_FILE=str(run/"content.tsv"), QUEUE_AFTER=str(pos))
        assert len(lines) == min(25, len(queue)-pos)
        for line in lines:
            number, *row = line.split("\t")
            assert int(number) == len(pages)+1
            pages.append(tuple(row))
    assert pages == queue
    verify_set(["."], set(production) | set(tests), "true")
    verify_set(["tests", "A.cs"], ["A.cs", "tests/unit.cs"], "auto")
    verify_set(["Opaque"], ["Opaque/App.csproj", "Opaque/code.cs"], "auto")
    verify_set(["tests/unit.cs"], [], "false")
    verify_set(["a.spec.ts"], ["a.spec.ts"], "auto")
    verify_set(["many", "many/p01.go"], [p for p in production if p.startswith("many/")])
    extract_first_bash_block = r'''set -o pipefail
awk 'BEGIN {copy=0; seen=0} /^```bash$/ {if (!seen) {copy=1; seen=1; next}} copy && /^```$/ {exit} copy {print}' "$PACKAGE/references/file-priority.md" |
  bash -s -- "$@"'''
    lexical_first_page = invoke(extract_first_bash_block, ".", SELECTION_OUTPUT="lexical", PAGE_SIZE="25", AFTER="")
    assert lexical_first_page == sorted(production)[:25]
    invoke(select, "../outside", success=False)
    invoke(select, "linked", success=False)
    invoke(select, "linked/outside.cs", success=False)
    invoke(select, "A.cs", "../outside", success=False)
    verify_set(["."], production)
    (run/"content.tsv").unlink()
    # Real late rg error after an earlier valid dictionary row; no published score survives.
    broken = sandbox/"broken package"
    (broken/"rules").mkdir(parents=True)
    (broken/"rules/file-priority-signals.md").write_text(
        "```tsv\nRISK-001\t5\tfiles\tProcess\nRISK-002\t1\tfiles\t([\n```\n", encoding="utf-8")
    invoke(score, str(broken), str(run), PACKAGE=str(broken), success=False)
    assert not (run/"content.tsv").exists()
    assert len(rows("base.tsv")) == len(production) and all(r[0] == "0" for r in rows("base.tsv"))
    # No deadline executable on PATH. The already committed base is still usable.
    invoke("PATH=/nonexistent\n"+score, str(package), str(run), success=False)
    first = invoke(lexical_page, BASE_FILE=str(run/"base.tsv"))
    assert first == sorted(production)[:25]
    (run/"base.tsv").unlink()
    names = []
    while True:
        batch = invoke(select, ".", SELECTION_OUTPUT="lexical", AFTER=names[-1] if names else "")
        assert batch == sorted(production)[len(names):len(names)+25]
        names.extend(batch)
        if len(batch) < 25:
            break
    assert names == sorted(production) and not (run/"base.tsv").exists()
    invoke(clean)
    assert not run.exists() and (outside/"outside.cs").is_file()


if __name__ == "__main__":
    for host in ("codex", "claude"):
        with tempfile.TemporaryDirectory() as tmp:
            exercise(REPO/"dist"/host/"plugins/security-auditor", Path(tmp).resolve())
        print(f"PASS {host}: selection, sorting, scope, fallback, paging, cleanup")
