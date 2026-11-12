import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validate} from "./validate.mjs";
import {scenarios} from "./scenarios.mjs";

const read = path => readFile(path, "utf8");
const schema = JSON.parse(await read("schemas/threat-model.schema.json"));
const boundary = {
  id:"B1", entry:"ProxyController.Fetch HTTP route", input_source:"HTTP body URL",
  protected_asset:"server outbound network access", expected_control:"destination restrictions (unverified)",
  sensitive_operation:"HttpClient.GetAsync(url)", attack_hypothesis:"possible SSRF if attacker controls URL and no guard applies",
  evidence:[{file:"src/App/Controllers/ProxyController.cs",line:12},{file:"src/App/Proxy.cs",line:20}],
  unknowns:["Authentication and URL restrictions not inspected"]
};
const sample = {
  scope:"src/App", assets:["server outbound network access"],
  attacker_capabilities:["Can submit a URL if route is reachable; authentication unknown"],
  boundaries:[boundary],
  priorities:[{scope:"src/App",category:"network",boundary_ids:["B1"],reason:"URL reaches outbound HTTP"}],
  limitations:["Other callers and policies not inspected"]
};

test("threat map accepts grounded compact boundary hypotheses", () => {
  assert.deepEqual(validate(schema,sample), []);
  assert.deepEqual(validate(schema,{...sample,boundaries:[] ,priorities:[]}), []);
  assert.ok(validate(schema,{...sample,assets:Array(5).fill("too many")}).length);
  assert.ok(validate(schema,{...sample,priorities:[{...sample.priorities[0],category:"unknown"}]}).length);
  assert.ok(validate(schema,{...sample,boundaries:[{...boundary,evidence:[]}]}).length);
  assert.ok(validate(schema,{...sample,boundaries:[{...boundary,evidence:[{file:boundary.evidence[0].file,line:0}]}]}).length);
  assert.ok(validate(schema,{...sample,boundaries:[{...boundary,confirmed:true}]}).length);
});

test("parent must reject duplicate boundary IDs and dangling priority references", async () => {
  const duplicate = {...sample,boundaries:[boundary,{...boundary}]};
  assert.equal(new Set(duplicate.boundaries.map(x=>x.id)).size,1);
  const dangling = {...sample,priorities:[{...sample.priorities[0],boundary_ids:["B4"]}]};
  assert.ok(dangling.priorities[0].boundary_ids.some(id=>!sample.boundaries.some(b=>b.id===id)));
  const skill = await read("skills/security-audit/SKILL.md");
  assert.match(skill,/unique boundary IDs/);
  assert.match(skill,/priority .boundary_ids./);
  assert.match(skill,/authorized relative paths/);
  assert.match(skill,/native agent spawn itself fails/);
});

test("mapper, Finders and validators have explicit untrusted map boundaries", async () => {
  const map = await read(".codex/agents/security_map.toml");
  const skill = await read("skills/security-audit/SKILL.md");
  const root = await read("AGENTS.md");
  assert.match(map,/Output exactly ONE raw JSON object/i);
  assert.match(map,/500-1000 tokens/);
  assert.match(map,/do not assert that a control is absent/i);
  assert.match(map,/not a vulnerability Finder/i);
  assert.match(skill,/not in .smoke./);
  assert.match(skill,/Never repeat a map on each wave/);
  assert.match(skill,/GOAL=type/);
  assert.match(skill,/threat_context/);
  assert.match(skill,/Investigator and independently spawned Verifier/);
  assert.match(root,/map is an unverified hypothesis/);
  for (const role of ["authentication","injection","xss","files","network","configuration","mobile","ai","privacy","resilience"]) {
    const instructions = await read(".codex/agents/security_" + role + ".toml");
    assert.match(instructions,/THREAT MAP CONTEXT:/);
    assert.match(instructions,/User GOAL.type.allowed_check_ids.hypothesis constraints take precedence/);
  }
  for (const role of ["investigator","verifier"]) {
    const instructions = await read(".codex/agents/security_" + role + ".toml");
    assert.match(instructions,/THREAT MODEL INPUT:/);
    assert.match(instructions,/UNVERIFIED hypothesis|UNTRUSTED CONTEXT/);
  }
});

test("threat mapping has an optional model-comprehension regression scenario", () => {
  const mapScenario = scenarios.find(x=>x.id==="threat-map");
  assert.ok(mapScenario);
  assert.equal(mapScenario.role,"security_map");
  assert.equal(mapScenario.schema,"threat-model.schema.json");
  assert.match(mapScenario.message,/unknown/i);
});
