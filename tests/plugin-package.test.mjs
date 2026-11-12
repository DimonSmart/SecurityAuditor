import test from "node:test";
import assert from "node:assert/strict";
import {readFile, readdir, stat} from "node:fs/promises";
import {createHash} from "node:crypto";
import {join} from "node:path";

const roles=["map","authentication","injection","xss","files","network",
  "configuration","mobile","ai","privacy","resilience","investigator","verifier","inspector"];
const required=[
  ".codex-plugin/plugin.json","skills/security-audit/SKILL.md",
  "rules/sec-to-cwe.md","rules/security-code-audit-checklist.md",
  "schemas/threat-model.schema.json","schemas/scan-result.schema.json",
  "schemas/investigation.schema.json","schemas/verification.schema.json",
  "references/root-guardrails.md",
  ...Array.from({length:10},(_,i)=>"agents/"+String(i+1).padStart(2,"0")+"-"+
    ["authentication","injection","xss","files","network","configuration","mobile","ai","privacy","resilience"][i]+".md"),
  "agents/verifier.md",...roles.map(role=>"skills/security-internal-"+role+"/SKILL.md")
];
const schemaHashes={
  "threat-model":"2d289042064f9ec6c3293d9cf83bbd5c4fb1ebab",
  "scan-result":"beffe394e11be57f6b1bbfee18bc44182b58c991",
  "investigation":"1b06b06c2864bb8c6ea55a29aac4b79ee938ebca",
  "verification":"7e3366cd934d0193b231afdea91be14124cf82a5"
};
test("portable plugin includes every referenced role, asset and exactly one manifest", async () => {
  for(const path of required) assert.ok((await stat(path)).isFile(),path);
  const manifest=JSON.parse(await readFile(".codex-plugin/plugin.json","utf8"));
  assert.equal(manifest.name,"security-auditor");
  assert.equal(manifest.skills,"./skills/");
  assert.equal((await readdir("skills")).filter(x=>x.startsWith("security-internal-")).length,14);
  assert.rejects(stat("plugin.json"),{code:"ENOENT"});
  assert.rejects(stat(".codex/agents"),{code:"ENOENT"});
  const publicSkill=await readFile("skills/security-audit/SKILL.md","utf8");
  for(const s of ["ROLE_SKILL","security-internal-","generic","actual absolute path","BLOCKED",
    "references/root-guardrails.md","fork_turns","TARGET","SCOPE","TASK_ID","stop_reason=blocked"]) {
    assert.ok(publicSkill.includes(s),s);
  }
  assert.doesNotMatch(publicSkill,/Read `AGENTS\.md` first|\.codex\/agents\/security_\*\.toml/);
  for(const role of roles){
    const file=await readFile("skills/security-internal-"+role+"/SKILL.md","utf8");
    assert.match(file,new RegExp("^name: security-internal-"+role+"$","m"));
    assert.match(file,/^description: /m);
    assert.match(file,/Original role protocol \(authoritative\)/);
    assert.match(file,/read this \*\*entire installed SKILL.md\*\*/);
    assert.match(file,/BLOCKED/);
  }
});
test("SEC checklist remains 74 checks and four schemas have unchanged blob hashes", async () => {
  const checklist=await readFile("rules/security-code-audit-checklist.md","utf8");
  for(let n=1;n<=74;n++) assert.ok(checklist.includes("SEC-"+String(n).padStart(3,"0")),n);
  for(const [name,sha] of Object.entries(schemaHashes)){
    const buf=await readFile(join("schemas",name+".schema.json"));
    const actual=createHash("sha1").update(Buffer.concat([Buffer.from("blob "+buf.length+"\0"),buf])).digest("hex");
    assert.equal(actual,sha,name+" schema changed");
  }
});
test("public plugin uses no checkout as runtime dependency", async () => {
  const guardrails=await readFile("references/root-guardrails.md","utf8");
  const publicSkill=await readFile("skills/security-audit/SKILL.md","utf8");
  assert.match(guardrails,/Codex cache are immutable/);
  assert.match(publicSkill,/same installed package root/);
  assert.match(publicSkill,/do not write under TARGET or plugin/i);
  assert.doesNotMatch(publicSkill,/this SecurityAuditor checkout|\.security-audit\/findings.txt/);
});
