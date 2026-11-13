import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validateMap,validateInvestigator,validateVerifier} from "./prompt-evals/validate-role-lines.mjs";

const map="P network\nsrc/App/Proxy.cs:20 | User-controlled URL reaches HTTP client; restrictions unknown";
const inv="STATUS suspected\nWHY Public library accepts entry names and writes outside the configured root.\nsrc/Lib/Archive.cs:10-14 | Public entrypoint and file write";
const ver="STATUS confirmed\nSEVERITY high\nWHY Caller-controlled input reaches destructive sink without any path boundary control.\nsrc/Controller.cs:22-27 | Caller-provided name\nsrc/DeleteService.cs:42-48 | Delete sink";

test("Map accepts P/LOCATION, NO_PRIORITIES and bounded LIMIT",()=>{
 assert.deepEqual(validateMap(map),[]);
 assert.deepEqual(validateMap("NO_PRIORITIES\nLIMIT No numbered source provided"),[]);
 assert.ok(validateMap("P network\nsrc/App/Proxy.cs:20").length,"priority must explain why");
 assert.ok(validateMap("P unknown\nsrc/App/Proxy.cs:20 | reason").length);
 assert.ok(validateMap("NO_PRIORITIES\n"+map).length);
 assert.ok(validateMap("P network\n../Escaped.cs:8 | reason").length);
 assert.ok(validateMap("{\"priorities\":[]}").length);
 assert.ok(validateMap("LIMIT no source").length,"LIMIT alone is not a priority result");
 assert.ok(validateMap(Array.from({length:7},(_,i)=>"P files\nsrc/F.cs:"+(i+1)+" | reason").join("\n")).length);
});

test("Investigator: status and WHY with evidence; NEED only observed file paths",()=>{
 assert.deepEqual(validateInvestigator(inv),[]);
 assert.deepEqual(validateInvestigator("STATUS not_issue\nWHY Existing positive guard excludes all supported attack paths.\nsrc/App/Guard.cs:24-32 | Guard always applies"),[]);
 assert.deepEqual(validateInvestigator("STATUS needs_context\nWHY Caller and attacker-controlled inputs remain unknown.\nNEED src/App/DeleteController.cs"),[]);
 assert.ok(validateInvestigator("STATUS not_issue\nWHY No exploit shown").length,"negative review needs citations");
 assert.ok(validateInvestigator("STATUS suspected\nWHY Risk, but no file citation").length);
 assert.ok(validateInvestigator("STATUS confirmed\nWHY Investigator cannot confirm").length);
 assert.ok(validateInvestigator("STATUS needs_context\nWHY Unknown caller\nNEED ../F.cs").length);
 assert.ok(validateInvestigator("STATUS needs_context\nWHY Unknown caller\nNEED src/F.cs\nsrc/F.cs:3").length,"NEED must be last");
 assert.ok(validateInvestigator("STATUS needs_context\nWHY Missing\nsrc/F.cs:0").length);
 assert.ok(validateInvestigator("{\"candidate_id\":\"C1\",\"status\":\"suspected\"}").length);
});

test("Verifier: severity only for confirmed, proof citations for decisive outcomes",()=>{
 assert.deepEqual(validateVerifier(ver),[]);
 assert.deepEqual(validateVerifier("STATUS false_positive\nWHY Input is blocked by a concrete ownership guard.\nsrc/Guard.cs:18-29 | All callers use the guard"),[]);
 assert.deepEqual(validateVerifier("STATUS needs_verification\nWHY Attacker control and entrypoint not demonstrated."),[]);
 assert.ok(validateVerifier("STATUS confirmed\nWHY Impact claimed\nsrc/F.cs:5").length,"severity required");
 assert.ok(validateVerifier("STATUS confirmed\nSEVERITY none\nWHY Impact claimed\nsrc/F.cs:5").length);
 assert.ok(validateVerifier("STATUS confirmed\nSEVERITY high\nWHY No citation").length);
 assert.ok(validateVerifier("STATUS false_positive\nSEVERITY none\nWHY Guard prevents attack\nsrc/F.cs:5").length);
 assert.ok(validateVerifier("STATUS false_positive\nWHY No affirmative counterevidence").length);
 assert.ok(validateVerifier("STATUS needs_verification\nSEVERITY low\nWHY Missing caller").length);
 assert.ok(validateVerifier("{\"status\":\"confirmed\"}").length);
});

test("role protocols and installed specialist references do not require LLM JSON",async()=>{
 for(const p of ["schemas/threat-model.lines.md","schemas/investigation.lines.md","schemas/verification.lines.md"]){
  const text=await readFile(p,"utf8");assert.ok(text.includes("relative/path:line[-endLine]"),p);
 }
 const agents=["01-authentication","02-injection","03-xss","04-files","05-network","06-configuration","07-mobile","08-ai","09-privacy","10-resilience"];
 for(const a of agents){
  const text=await readFile("agents/"+a+".md","utf8");
  assert.match(text,/finder-results\.lines\.md/);
  assert.doesNotMatch(text,/Return only the JSON object/i);
 }
 const reference=await readFile("agents/verifier.md","utf8");
 assert.match(reference,/verification\.lines\.md/);
 assert.doesNotMatch(reference,/Return a JSON object/i);
 const root=await readFile("skills/security-audit/SKILL.md","utf8");
 for(const proto of ["threat-model.lines.md","investigation.lines.md","verification.lines.md"]){
  assert.ok(root.includes(proto),proto);
 }
});
