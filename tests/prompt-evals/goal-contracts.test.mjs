import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const read = path => readFile(path, "utf8");
const roles = ["authentication","injection","xss","files","network",
  "configuration","mobile","ai","privacy","resilience"];

test("goal modes retain bounded native-only verified auditing", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  const root = await read("references/root-guardrails.md");
  for (const term of ["GOAL=count", "GOAL=type", "GOAL=hypothesis",
    "MAX_WAVES=4", "MAX_INVESTIGATIONS=12", "confirmed_count",
    "hypothesis_refuted", "budget_exhausted", "invalid_goal"]) {
    assert.ok(skill.includes(term), "missing goal contract term " + term);
  }
  assert.match(skill, /status=confirmed/);
  assert.match(skill, /Deduplicat/i);
  assert.match(root, /Root[\s\S]*?deduplicat/i);
  assert.match(root, /Verifier/);
});

test("all ten Finders honor precise types, allowed IDs and no quota padding", async () => {
  for (const role of roles) {
    const prompt = await read("skills/security-internal-" + role + "/SKILL.md");
    for (const term of ["FOCUSED GOAL FILTER:", "allowed_check_ids",
      "vulnerability_focus", "hypothesis_location", "candidates: []",
      "Never include adjacent checks", "not a Finder quota"]) {
      assert.ok(prompt.includes(term), "security_" + role + " missing " + term);
    }
    assert.match(prompt, /COVERAGE AND CANDIDATE GATE:/);
    assert.match(prompt, /ONE canonical `check_id`/);
    assert.doesNotMatch(prompt, /SEC check_ids|all six fields|category \(exactly/);
  }
});

test("focused role evaluation uses compact Finder JSON contract", async () => {
  const {scenarios} = await import("./scenarios.mjs");
  const s = scenarios.find(x => x.id === "focused-files");
  assert.ok(s);
  assert.equal(s.role, "security_files");
  assert.match(s.message, /allowed_check_ids=SEC-031/);
  assert.match(s.message, /NOT SEC-029/);
  const schema = JSON.parse(await read("schemas/scan-result.schema.json"));
  assert.equal(schema.additionalProperties, false);
  assert.equal(schema.properties.candidates.maxItems, 12);
  assert.deepEqual(schema.required,["searched","complete_for_scope","limitations","candidates"]);
  assert.deepEqual(schema.properties.candidates.items.required,["file","line","check_id","reason"]);
});
