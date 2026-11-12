import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const read = path => readFile(path, "utf8");

test("T1 and T7: FullScan validates first and resets history exactly once", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  assert.match(skill, /FullScan:\*\* after all validation, create or \*\*truncate history exactly once at the beginning\*\*/);
  assert.match(skill, /before mapping or Finder/);
  assert.match(skill, /Never consult prior findings for exclusion/);
  assert.match(skill, /later FullScan again clears the old file/);
});

test("T2, T3, T4 and T5: skip old keys but preserve independent SEC IDs and overloads", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  for (const phrase of [
    "one `check_id` per candidate",
    "distinct SEC IDs at the same location are separate candidate/SEC-ID work items",
    "Assign unique candidate IDs in Root Codex",
    "history hit for one SEC ID must not exclude another SEC ID",
    "actual declaration line of the enclosing method",
    "Multiple same-SEC-ID calls in one method share the key",
    "Different overloaded methods with different declaration lines stay distinct",
    "skip exact history keys before Investigator and Verifier",
    "in-memory per-run set of keys",
  ]) assert.ok(skill.includes(phrase), "Missing scan-history contract: " + phrase);
  assert.match(skill, /Compare all three components \*\*exactly\*\*/);
  assert.match(skill, /no fuzzy matching, nearby-line heuristics, AST, Git diff or fingerprints/);
});

test("T6 and T8: only completed investigations are persisted, immediately", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  const expected = new Map([
    ["Finder candidate", "No"],
    ["Investigator `not_issue`", "Yes"],
    ["Investigator `needs_context`", "No"],
    ["Investigator `suspected` before Verifier", "No"],
    ["Verifier `confirmed`", "Yes"],
    ["Verifier `false_positive`", "Yes"],
    ["Verifier `needs_verification`", "No"],
    ["Invalid agent JSON, agent failure or inconclusive review", "No"],
  ]);
  for (const [outcome,decision] of expected) {
    assert.ok(skill.includes("| " + outcome + " | " + decision + " |"), outcome);
  }
  assert.match(skill, /Append immediately after a completed review/);
  assert.match(skill, /Verify the append by reading back the file/);
  assert.match(skill, /An interrupted audit can be resumed by IncrementalScan/);
});

test("T9: count only unique, new Verifier confirmations", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  assert.match(skill, /counts only \*\*new, distinct Verifier-confirmed\*\* vulnerabilities/);
  assert.match(skill, /start at \*\*zero\*\*, regardless of history/);
  assert.match(skill, /Historical skipped keys, false positives, `not_issue` and Finder candidates never count/);
});

test("T10: omitted SCAN_MODE, smoke and discovery stay stateless", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  const agents = await read("references/root-guardrails.md");
  assert.match(skill, /If `SCAN_MODE` is \*\*omitted\*\*, keep the original \*\*stateless\*\* workflow/);
  assert.match(skill, /`smoke` and `discovery` are unchanged/);
  assert.match(skill, /Reject unknown `SCAN_MODE`, its use without `MODE=full`/);
  assert.match(agents, /Root Codex alone/);
  assert.match(agents, /read-only target/);
});

test("history path guardrails, report fields and documented limitations", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  const readme = await read("README.md");
  for (const s of [
    "FINDINGS_FILE=~/.security-auditor/findings/<project-key>/findings.txt", "symlink escapes",
    "FINDINGS_FILE` aliasing `OUTPUT", "stop_reason=blocked",
    "previous_findings", "known_candidates_skipped", "new_reviewed_findings",
    "new_confirmed", "new_false_positives", "new_not_issues", "history_total",
    "does not track code coverage"
  ]) assert.ok(skill.includes(s), "Missing guardrail/report: " + s);
  for (const s of ["SCAN_MODE=FullScan", "SCAN_MODE=IncrementalScan",
    "src/FileService.cs:40 SEC-031", "Intentional v1 limitations",
    "per-project"
  ]) assert.ok(readme.includes(s), "Missing documentation: " + s);
});

test("compact Finder and unchanged Investigator/Verifier schemas remain strict", async () => {
  const inv = JSON.parse(await read("schemas/investigation.schema.json"));
  const ver = JSON.parse(await read("schemas/verification.schema.json"));
  const finder = JSON.parse(await read("schemas/scan-result.schema.json"));
  assert.deepEqual(inv.properties.status.enum, ["suspected", "not_issue", "needs_context"]);
  assert.deepEqual(ver.properties.status.enum, ["confirmed", "false_positive", "needs_verification"]);
  for (const schema of [inv, ver, finder]) assert.equal(schema.additionalProperties, false);
  assert.deepEqual(finder.required, ["searched","complete_for_scope","limitations","candidates"]);
  assert.deepEqual(finder.properties.candidates.items.required, ["file","line","check_id","reason"]);
  assert.equal(finder.properties.candidates.maxItems,12);
});
