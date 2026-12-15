"""Development-only, deterministic package builder. Python 3.10+, standard library."""
import argparse
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("skills", "references", "rules", "schemas")
ROLE_NAMES = "discovery triage inspector investigator verifier".split()
SKILLS = {"security-audit", "security-scanner"} | {"security-internal-" + r for r in ROLE_NAMES}
TOKEN = re.compile(r"\{\{[A-Z_]+\}\}")
HOST_ONLY = re.compile(r"\b(?:Codex|Claude Code|fork_turns|sandbox_permissions|require_escalated|spawn_agent|wait_agent)\b", re.I)

def read(path):
    return path.read_text(encoding="utf-8")

def render(value, tokens):
    value = TOKEN.sub(lambda m: tokens[m[0][2:-2]], value)
    if TOKEN.search(value):
        raise ValueError("Unresolved template")
    return value

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value.encode("utf-8"))

def check(condition, message):
    if not condition:
        raise ValueError(message)

def validate_priority_dictionary(content):
    blocks = re.findall(r"(?ms)^```tsv\n(.*?)^```$", content)
    check(len(blocks) == 1, "Priority dictionary needs one TSV block")
    rows = blocks[0].splitlines()
    check(bool(rows), "Empty priority dictionary")
    seen = set()
    for row in rows:
        fields = row.split("\t")
        check(len(fields) == 4, "Priority signal needs ID, weight, category and pattern")
        signal, weight, category, pattern = fields
        check(re.fullmatch(r"RISK-\d{3}", signal) and signal not in seen,
              f"Invalid or duplicate priority signal: {signal}")
        check(weight in {"1", "5", "10"}, f"Invalid priority weight: {signal}")
        check(re.fullmatch(r"[a-z][a-z0-9-]*", category), f"Invalid category: {signal}")
        check(bool(pattern) and "\r" not in pattern, f"Invalid pattern: {signal}")
        try:
            expression = re.compile(pattern)
        except re.error as error:
            raise ValueError(f"Invalid priority pattern: {signal}") from error
        check(expression.search("") is None, f"Empty-match priority pattern: {signal}")
        seen.add(signal)

def source_files():
    for group in GROUPS:
        for path in sorted((ROOT / "src" / group).rglob("*")):
            check(not path.is_symlink(), f"Unexpected symlink: {path}")
            if path.is_file():
                check(path.suffix == ".md", f"Non-declarative source: {path}")
                yield path

def build(platform, destination):
    version = json.loads(read(ROOT / "version.json"))["version"]
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid version")
    platform_root = ROOT / "platforms" / platform
    manifest_dir = ".codex-plugin" if platform == "codex" else ".claude-plugin"
    market_dir = ".agents/plugins" if platform == "codex" else ".claude-plugin"
    plugin = destination / "plugins/security-auditor"
    command = "$security-scanner" if platform == "codex" else "/security-auditor:security-scanner"
    tokens = {
        "VERSION": version,
        "HOST_ROOT_RESOLUTION": read(platform_root / "root-resolution.md").strip(),
        "HOST_SCANNER_COMMAND": command,
        "HOST_INVOCATION_HELP": ("Use the Skill in Codex CLI via " if platform == "codex" else
                                 "Use the namespaced Skill in Claude Code via ") + command + ".",
    }
    for path in source_files():
        rel = path.relative_to(ROOT / "src")
        value = read(path)
        check(not HOST_ONLY.search(value), f"Host-specific source: {rel}: {HOST_ONLY.search(value)}")
        write(plugin / rel, render(value, tokens))
    write(plugin / "references/platform-delegation.md", read(platform_root / "delegation.md"))
    for name, base in (("plugin", plugin / manifest_dir), ("marketplace", destination / market_dir)):
        content = render(read(platform_root / "templates" / (name + ".json")), tokens)
        json.loads(content)
        write(base / (name + ".json"), content)
    validate(platform, destination, version)

def validate(platform, destination, version):
    plugin = destination / "plugins/security-auditor"
    validate_priority_dictionary(read(plugin / "rules/file-priority-signals.md"))
    actual = {p.parent.name for p in (plugin / "skills").glob("*/SKILL.md")}
    check(actual == SKILLS, f"Skill set mismatch: {actual ^ SKILLS}")
    for name in SKILLS:
        s = read(plugin / "skills" / name / "SKILL.md")
        check(s.startswith("---\n") and re.search(r"(?m)^name: " + re.escape(name) + r"$", s)
              and re.search(r"(?m)^description: ", s), f"Invalid skill {name}")
    for rel in ("rules/security-code-audit-checklist.md", "rules/sec-to-cwe.md"):
        ids = set(re.findall(r"\bSEC-\d{3}\b", read(plugin / rel)))
        check(ids == {f"SEC-{i:03d}" for i in range(1,75)}, f"SEC mismatch: {rel}")
    canonical = read(plugin / "rules/security-code-audit-checklist.md")
    threat_map = read(plugin / "rules/discovery-threat-map.md")
    titles = re.findall(r"(?m)^- \[ \] \*\*(SEC-\d{3} — .+?)\*\*", canonical)
    mapped = re.findall(r"(?m)^- (SEC-\d{3} — .+)$", threat_map)
    check(len(titles) == 74 and mapped == titles, "Discovery threat map drift")
    triage_map = read(plugin / "rules/security-triage-sec-map.md")
    triage_ids = re.findall(r"(?m)^- (SEC-\d{3}) — .+$", triage_map)
    check(triage_ids == [f"SEC-{i:03d}" for i in range(1,75)], "Triage SEC map must contain all 74 checks once, in order")
    for rel in ("references/root-v2-workflow.md", "references/execution-profiles.md",
                "references/root-history-workflow.md", "schemas/discovery-results.lines.md",
                "schemas/triage-results.lines.md", "rules/security-triage-sec-map.md"):
        check((plugin / rel).is_file(), f"Missing V2 resource: {rel}")
    workflow = read(plugin / "references/root-v2-workflow.md")
    for setting in ("TRIAGE_MAX_FILES=4", "TRIAGE_MAX_BATCH_BYTES=16384", "TRIAGE_MAX_FILE_BYTES=16384"):
        check(setting in workflow, f"Missing internal Triage default: {setting}")
    manifest_path = plugin / (".codex-plugin" if platform == "codex" else ".claude-plugin") / "plugin.json"
    market_path = destination / (".agents/plugins" if platform == "codex" else ".claude-plugin") / "marketplace.json"
    manifest = json.loads(read(manifest_path))
    market = json.loads(read(market_path))
    check(manifest["version"] == version and manifest["name"] == "security-auditor", "Manifest identity mismatch")
    entry = market["plugins"][0]
    path = entry["source"]["path"] if platform == "codex" else entry["source"]
    check(path == "./plugins/security-auditor" and entry["name"] == manifest["name"], "Invalid marketplace source")
    if platform == "claude":
        check(entry["version"] == version and market["owner"]["name"], "Invalid Claude marketplace")
    else:
        check(manifest["skills"] == "./skills/" and entry["source"]["source"] == "local", "Invalid Codex marketplace")
    forbidden = re.compile(r"\b(?:Claude Code|CLAUDE_PLUGIN_ROOT)\b" if platform == "codex"
                           else r"\b(?:Codex|fork_turns|sandbox_permissions|require_escalated)\b", re.I)
    for file in destination.rglob("*"):
        if not file.is_file():
            continue
        check(file.suffix in (".md", ".json") and not file.is_symlink(), f"Non-declarative artifact: {file}")
        content = read(file)
        check(not TOKEN.search(content), f"Unresolved template: {file}")
        check(not forbidden.search(content), f"Wrong host instruction: {file}")
        if file.suffix == ".md":
            # Markdown links relative to the document, and literal installed-resource references.
            prose = re.sub(r"(?ms)^```[^\n]*\n.*?^```[ \t]*$", "", content)
            for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", prose):
                target = target.split("#", 1)[0]
                if target and not re.match(r"^[a-z]+:|^/", target):
                    check((file.parent / target).exists(), f"Broken link: {file}: {target}")
            for target in re.findall(r"\b(?:rules|schemas|references|roles)/[a-zA-Z0-9._/-]+\.md\b", content):
                check((plugin / target).is_file(), f"Missing installed resource: {file}: {target}")

def archive(directory, output):
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for file in sorted(directory.rglob("*")):
            if file.is_file():
                info = zipfile.ZipInfo(file.relative_to(directory).as_posix(), date_time=(1980,1,1,0,0,0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, file.read_bytes(), compresslevel=9)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=("all","codex","claude"), default="all")
    args = parser.parse_args()
    dist = ROOT / "dist"
    check(not dist.is_symlink(), "Unsafe dist symlink")
    dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dist) as tmp:
        stage = Path(tmp)
        for platform in ("codex","claude") if args.platform == "all" else (args.platform,):
            folder = stage / platform
            build(platform, folder)
            zip_name = f"security-auditor-{platform}.zip"
            archive(folder, stage / zip_name)
            target = dist / platform
            check(not target.is_symlink(), f"Unsafe output symlink: {target}")
            if target.exists():
                shutil.rmtree(target)
            shutil.move(folder, target)
            (stage / zip_name).replace(dist / zip_name)
            print(f"Validated {target}")

if __name__ == "__main__":
    main()
