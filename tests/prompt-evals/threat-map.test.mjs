import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validate} from "./validate.mjs";
import {scenarios} from "./scenarios.mjs";

const read = path => readFile(path, "utf8");
const schema = JSON.parse(await read("schemas/threat-model.schema.json"));
const priority = {
  scope:"src/App", category:"network", file:"src/App/Proxy.cs", line:20,
  why:"User-controlled URL may reach outbound HTTP; authentication and URL restrictions are unknown"
};
const sample = {
  priorities:[priority],
  limitations:["Other callers, policies and network restrictions not inspected"]
};

test("priority map accepts evidence-anchored suggestions and empty discovery", () => {
  assert.deepEqual(validate(schema,sample), []);
  assert.deepEqual(validate(schema,{priorities:[],limitations:["No supported priority found"]}), []);
  assert.ok(validate(schema,{...sample,priorities:Array(7).fill(priority)}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...priority,category:"unknown"}]}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...priority,line:0}]}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...priority,file:""}]}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...priority,why:""}]}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...priority,boundary_ids:["B1"]}]}).length);
  assert.ok(validate(schema,{...sample,assets:["redundant"]}).length);
  assert.deepEqual(Object.keys(schema.properties).sort(),["limitations","priorities"]);
});

test("parent checks source paths and trust of priority hints", async () => {
  const skill = await read("skills/security-audit/SKILL.md");
  assert.match(skill,/authorized TARGET-relative/);
  assert.match(skill,/actually observed source inside the chosen scope/);
  assert.match(skill,/category-to-Finder mapping/);
  assert.match(skill,/native spawning fails/);
  assert.match(skill,/valid map with no grounded priorities/i);
});

test("mapper, Finders and validators have explicit untrusted map boundaries", async () => {
  const map = await read("skills/security-internal-map/SKILL.md");
  const skill = await read("skills/security-audit/SKILL.md");
  const root = await read("references/root-guardrails.md");
  assert.match(map,/Output exactly ONE raw JSON object/i);
  assert.match(map,/150-400 tokens/);
  assert.match(map,/do not assert that a control is absent/i);
  assert.match(map,/not a vulnerability Finder/i);
  assert.match(skill,/not in .smoke./);
  assert.match(skill,/Never repeat a map on each wave/);
  assert.match(skill,/GOAL=type/);
  assert.match(skill,/threat_context/);
  assert.match(skill,/Investigator and independently spawned Verifier/);
  assert.match(root,/map priorities as unverified/i);
  for (const role of ["authentication","injection","xss","files","network","configuration","mobile","ai","privacy","resilience"]) {
    const instructions = await read("skills/security-internal-" + role + "/SKILL.md");
    assert.match(instructions,/THREAT MAP CONTEXT:/);
    assert.match(instructions,/User GOAL.type.allowed_check_ids.hypothesis constraints take precedence/);
  }
  for (const role of ["investigator","verifier"]) {
    const instructions = await read("skills/security-internal-" + role + "/SKILL.md");
    assert.match(instructions,/THREAT MODEL INPUT:/);
    assert.match(instructions,/UNVERIFIED (?:hypothesis|source-anchored Finder priority hint)|UNTRUSTED CONTEXT/);
  }
});

test("threat mapping has an optional model-comprehension regression scenario", () => {
  const mapScenario = scenarios.find(x=>x.id==="threat-map");
  assert.ok(mapScenario);
  assert.equal(mapScenario.role,"security_map");
  assert.equal(mapScenario.schema,"threat-model.schema.json");
  assert.match(mapScenario.message,/unknown/i);
});
