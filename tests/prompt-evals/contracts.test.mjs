import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validate} from "./validate.mjs";
import {scenarios} from "./scenarios.mjs";

const load = async name => JSON.parse(await readFile("schemas/" + name, "utf8"));
const evidence = {file:"src/App/DeleteService.cs", line:22, reason:"Direct call to File.Delete"};
const finder = {searched:["src/App/DeleteService.cs"],
  complete_for_scope:false,limitations:["Only one excerpt inspected"],
  candidates:[{file:evidence.file,line:evidence.line,check_id:"SEC-031",
    reason:"Observed potentially unsafe input-to-sink flow"}]};
const investigator = {candidate_id:"C7",status:"needs_context",trace:"Caller and input provenance unknown",
  evidence:[evidence],requested_files:[]};
const verifier = {candidate_id:"C1",status:"needs_verification",severity:"none",
  reason:"No demonstrated entry or impact",evidence:[evidence]};

test("all scenarios reference known role contracts", async () => {
  assert.equal(scenarios.length, 9);
  for (const s of scenarios) {
    assert.ok(s.role.startsWith("security_"));
    assert.ok(s.message.length > 20);
    await load(s.schema);
  }
});
test("Finder accepts a valid record and rejects unknown fields or missing candidates", async () => {
  const schema = await load("scan-result.schema.json");
  assert.deepEqual(validate(schema, finder), []);
  assert.ok(validate(schema, {...finder, candidates: undefined}).length);
  const {candidates, ...missing} = finder;
  assert.ok(validate(schema, missing).length);
  assert.ok(validate(schema, {...finder, unexpected:"value"}).length);
  assert.ok(validate(schema, {...finder, candidates:[{...finder.candidates[0],line:0}]}).length);
  assert.ok(validate(schema, {...finder, candidates:[{...finder.candidates[0],check_id:"SEC-099"}]}).length);
  assert.ok(validate(schema, {...finder, candidates:[{...finder.candidates[0],check_id:["SEC-031"]}]}).length);
  assert.ok(validate(schema, {...finder, candidates:[{...finder.candidates[0],check_ids:["SEC-031"]}]}).length);
  assert.ok(validate(schema, {...finder, candidates:[{...finder.candidates[0],symbol:"Delete"}]}).length);
  assert.ok(validate(schema, {...finder, category:"files"}).length);
  assert.ok(validate(schema, {...finder, scope:"src/App"}).length);
  assert.deepEqual(validate(schema,{...finder,candidates:[
    finder.candidates[0],{...finder.candidates[0],check_id:"SEC-032"}
  ]}), []);
  assert.deepEqual(validate(schema,{...finder,candidates:[]}), []);
  for (const key of ["searched","complete_for_scope","limitations","candidates"]) {
    const incomplete = {...finder};
    delete incomplete[key];
    assert.ok(validate(schema,incomplete).length, "missing required field " + key);
  }
  assert.deepEqual(Object.keys(schema.properties).sort(),
    ["searched","complete_for_scope","limitations","candidates"].sort());
  assert.deepEqual(schema.properties.candidates.items.required.sort(),
    ["file","line","check_id","reason"].sort());
});
test("Investigator enforces required fields, trace string, and bounded paths", async () => {
  const schema = await load("investigation.schema.json");
  assert.deepEqual(validate(schema, investigator), []);
  assert.ok(validate(schema, {...investigator,trace:["not a string"]}).length);
  assert.ok(validate(schema, {...investigator,status:"confirmed"}).length);
  assert.ok(validate(schema, {...investigator,requested_files:Array(9).fill("some/file.cs")}).length);
  assert.ok(validate(schema, {...investigator,notes:"invented"}).length);
});
test("Verifier only permits severity on confirmed cases", async () => {
  const schema = await load("verification.schema.json");
  assert.deepEqual(validate(schema, verifier), []);
  assert.ok(validate(schema, {...verifier,severity:"high"}).length);
  assert.ok(validate(schema, {...verifier,status:"false_positive",severity:"medium"}).length);
  assert.deepEqual(validate(schema, {...verifier,status:"confirmed",severity:"medium"}), []);
  assert.ok(validate(schema, {...verifier,status:"confirmed",severity:"none"}).length);
  assert.ok(validate(schema, {...verifier,extra:"unexpected"}).length);
});
