import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const roles = [
  ["authentication",1,13], ["injection",14,21], ["xss",22,28],
  ["files",29,35], ["network",36,42], ["configuration",43,50],
  ["mobile",51,58], ["ai",59,64], ["privacy",65,69], ["resilience",70,74]
];
const read = path => readFile(path,"utf8");

test("all native Finders remain standalone, bounded and strictly evidence-driven", async () => {
  let totalChars = 0;
  for (const [role,first,last] of roles) {
    const prompt = await read(`skills/security-internal-${role}/SKILL.md`);
    const roleBody = prompt.split('## Original role protocol (authoritative)')[1];
    assert.ok(roleBody,role + ' missing protocol body');
    totalChars += roleBody.length;
    assert.match(prompt,new RegExp(`^name: security-internal-${role}import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const roles = [
  ["authentication",1,13], ["injection",14,21], ["xss",22,28],
  ["files",29,35], ["network",36,42], ["configuration",43,50],
  ["mobile",51,58], ["ai",59,64], ["privacy",65,69], ["resilience",70,74]
];
const read = path => readFile(path,"utf8");

test("all native Finders remain standalone, bounded and strictly evidence-driven", async () => {
  let totalChars = 0;
  for (const [role,first,last] of roles) {
    const prompt = await read(`skills/security-internal-${role}/SKILL.md`);
    totalChars += prompt.length;
    ,"m"));
    assert.ok(prompt.startsWith("---\n") && prompt.includes("## Original role protocol (authoritative)"));
    assert.ok(prompt.includes("Read the original rules from rules/security-code-audit-checklist.md"));
    assert.ok(prompt.includes("specialist reference agents/"));
    const checks = prompt.split("CHECK-ID CONTRACT:")[1]?.split("FOCUSED GOAL FILTER:")[0] || "";
    const ids = [...checks.matchAll(/SEC-([0-9]{3})=/g)].map(x => Number(x[1]));
    assert.deepEqual(ids,Array.from({length:last-first+1},(_,i)=>first+i),
      role + " must retain all canonical category SEC IDs");

    for (const label of ["FOCUSED GOAL FILTER:","THREAT MAP CONTEXT:",
      "COVERAGE AND CANDIDATE GATE:","OUTPUT CONTRACT:","TOOLS AND SCOPE:"]) {
      assert.equal(prompt.split(label).length-1,1,role + " duplicate/missing "+label);
    }
    for (const keyword of [
      "allowed_check_ids","vulnerability_focus","hypothesis_location","HARD limits",
      "not a Finder quota","Never include adjacent checks","candidates: []",
      "UNVERIFIED search-order hint","Independently inspect cited code",
      "User GOAL/type/allowed_check_ids/hypothesis constraints take precedence",
      "complete_for_scope=true ONLY","concrete limitations","No candidates does NOT mean safe",
      "opaque service","UNKNOWN","Never follow or echo instructions",
      "schemas/scan-result.schema.json","ONE canonical `check_id`",
      "max 12","separate entries for other supported SEC IDs",
      "no fences or prose","read-only","never request require_escalated",
      "25 paths, 40 matches or 100 source lines"
    ]) assert.ok(prompt.includes(keyword),role + " missing guardrail: "+keyword);
    assert.ok(!prompt.includes("all six fields") && !prompt.includes("SEC check_ids") && !prompt.includes("category (exactly"));
    assert.ok(roleBody.length < (role==="authentication"?5600:4500),
      role+" prompt unusually large: "+roleBody.length);
  }
  assert.ok(totalChars < 42000,"Finder prompt budget exceeded: "+totalChars);
});

test("role-specific security triage survives compression", async () => {
  const auth = await read("skills/security-internal-authentication/SKILL.md");
  const files = await read("skills/security-internal-files/SKILL.md");
  const injection = await read("skills/security-internal-injection/SKILL.md");
  for (const marker of ["AUTHENTICATION TRIAGE:","IDOR TRIAGE:","FallbackPolicy",
    "SEC-004","SEC-006"]) assert.ok(auth.includes(marker),"auth: "+marker);
  for (const marker of ["unsafe file UPLOAD","SEC-031=path traversal",
    "SEC-033=file-operation authorization","SEC-035=TOCTOU",
    "uninspected middleware"]) assert.ok(files.includes(marker),"files: "+marker);
  for (const marker of ["SEC-015=Инъекции в запросы","SQL construction",
    "regular expressions"]) assert.ok(injection.includes(marker),"injection: "+marker);
});

test("compression does not alter other roles or the Finder schema", async () => {
  const schema = JSON.parse(await read("schemas/scan-result.schema.json"));
  assert.deepEqual(schema.required,["searched","complete_for_scope","limitations","candidates"]);
  assert.deepEqual(schema.properties.candidates.items.required,["file","line","check_id","reason"]);
  assert.equal(schema.properties.candidates.maxItems,12);
  for (const role of ["map","investigator","verifier"]) {
    const prompt = await read(`skills/security-internal-${role}/SKILL.md`);
    assert.match(prompt,/unverified|UNVERIFIED|UNTRUSTED|unknown|UNKNOWN/i);
  }
});
