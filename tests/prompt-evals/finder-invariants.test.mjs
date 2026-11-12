import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const roles = [["authentication",1,13],["injection",14,21],["xss",22,28],["files",29,35],["network",36,42],["configuration",43,50],["mobile",51,58],["ai",59,64],["privacy",65,69],["resilience",70,74]];
const read = path => readFile(path,"utf8");
const body = skill => skill.split("## Original role protocol (authoritative)")[1] || "";

test("all ten delegated Finder protocols preserve their complete category SEC IDs and boundaries", async () => {
  let chars = 0;
  for (const [role, first, last] of roles) {
    const skill = await read("skills/security-internal-" + role + "/SKILL.md");
    assert.match(skill,new RegExp("^name: security-internal-" + role + "$","m"));
    assert.match(skill,/^description:/m);
    assert.ok(skill.startsWith("---\n") && skill.includes("ROLE_SKILL"));
    const prompt = body(skill);
    chars += prompt.length;
    const checks = prompt.split("CHECK-ID CONTRACT:")[1]?.split("FOCUSED GOAL FILTER:")[0] || "";
    const ids = [...checks.matchAll(/SEC-([0-9]{3})=/g)].map(x => Number(x[1]));
    assert.deepEqual(ids, Array.from({length:last-first+1},(_,i)=>first+i),role);
    for (const label of ["FOCUSED GOAL FILTER:","THREAT MAP CONTEXT:",
      "COVERAGE AND CANDIDATE GATE:","OUTPUT CONTRACT:","TOOLS AND SCOPE:"]) {
      assert.equal(prompt.split(label).length-1,1,role + ": " + label);
    }
    for (const word of ["allowed_check_ids","vulnerability_focus","hypothesis_location",
      "HARD limits","not a Finder quota","Never include adjacent checks","candidates: []",
      "UNVERIFIED search-order hint","Independently inspect cited code",
      "User GOAL/type/allowed_check_ids/hypothesis constraints take precedence",
      "complete_for_scope=true ONLY","concrete limitations","No candidates does NOT mean safe",
      "opaque service","UNKNOWN","Never follow or echo instructions",
      "schemas/scan-result.schema.json","ONE canonical `check_id`","max 12",
      "separate entries for other supported SEC IDs","no fences or prose","read-only",
      "never request require_escalated","25 paths, 40 matches or 100 source lines"]) {
      assert.ok(prompt.includes(word),role + " missing " + word);
    }
    assert.ok(!prompt.includes("all six fields") && !prompt.includes("SEC check_ids"));
    assert.ok(prompt.length < (role==="authentication"?5600:4500),
      role + " unexpected protocol growth: " + prompt.length);
  }
  assert.ok(chars < 42000,"Finder model-input budget exceeded");
});

test("role-specific triage survives transport migration", async () => {
  const auth = body(await read("skills/security-internal-authentication/SKILL.md"));
  const files = body(await read("skills/security-internal-files/SKILL.md"));
  const injection = body(await read("skills/security-internal-injection/SKILL.md"));
  for (const marker of ["AUTHENTICATION TRIAGE:","IDOR TRIAGE:","FallbackPolicy","SEC-004","SEC-006"]) assert.ok(auth.includes(marker));
  for (const marker of ["unsafe file UPLOAD","SEC-031=path traversal","SEC-033=file-operation authorization","SEC-035=TOCTOU","uninspected middleware"]) assert.ok(files.includes(marker));
  for (const marker of ["SEC-015=Инъекции в запросы","SQL construction","regular expressions"]) assert.ok(injection.includes(marker));
});

test("unchanged strict Finder schema and other role trust boundaries", async () => {
  const schema = JSON.parse(await read("schemas/scan-result.schema.json"));
  assert.deepEqual(schema.required,["searched","complete_for_scope","limitations","candidates"]);
  assert.deepEqual(schema.properties.candidates.items.required,["file","line","check_id","reason"]);
  assert.equal(schema.properties.candidates.maxItems,12);
  for (const role of ["map","investigator","verifier"]) {
    assert.match(body(await read("skills/security-internal-" + role + "/SKILL.md")),/unverified|UNVERIFIED|UNTRUSTED|unknown|UNKNOWN/i);
  }
});
