import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {mkdtemp,mkdir,writeFile,readFile,access,chmod,rm,appendFile,symlink,cp} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join,resolve} from "node:path";

const src=resolve("scripts/Install-LocalPlugin.ps1");
const probe=spawnSync("pwsh",["-NoProfile","-Command","exit 0"],{encoding:"utf8"});
const pwsh=probe.error?null:"pwsh";
async function fixture(){
 const dir=await mkdtemp(join(tmpdir(),"security-auditor-install-test-"));
 const bin=join(dir,"bin"), root=join(dir,"owned"), state=join(dir,"state.json");
 await mkdir(bin);
 const cli=join(bin,"codex");
 await writeFile(cli,FAKE_CLI);
 await chmod(cli,0o755);
 const env={...process.env,PATH:bin+":"+process.env.PATH,SECURITY_TEST_CODEX_STATE:state};
 const fakeProbe=spawnSync(cli,["plugin","list","--json"],{encoding:"utf8",env});
 assert.equal(fakeProbe.status,0,"Fake Codex CLI failed: "+fakeProbe.stderr+" "+fakeProbe.stdout);
 const run=(mode,extra=[],script=src)=>{
  const result=spawnSync(pwsh,["-NoProfile","-File",script,"-Mode",mode,"-InstallRoot",root,...extra],
    {encoding:"utf8",env,timeout:30000});
  // PowerShell 7 can emit ANSI colors in redirected Status output on GitHub runners.
  return {...result,stdout:result.stdout?.replace(/\u001b\[[0-9;]*m/g,"") ?? ""};
 };
 return {dir,root,state,run,async close(){await rm(dir,{recursive:true,force:true});}};
}
const FAKE_CLI="#!/usr/bin/env node\nconst fs=require(\"fs\"), path=require(\"path\");\nconst file=process.env.SECURITY_TEST_CODEX_STATE;\nconst state=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,\"utf8\")):{installed:false,other:true,market:false,enabled:true,failAddOnce:false};\nconst args=process.argv.slice(2);\nconst save=()=>fs.writeFileSync(file,JSON.stringify(state));\nconst good=v=>{save();console.log(JSON.stringify(v));};\nconst id=\"security-auditor@security-auditor-local\";\nif(args[0]!==\"plugin\")process.exit(3);\nif(args[1]===\"list\"){\n const entries=[...(state.other?[{pluginId:\"other@personal\",name:\"other\",marketplaceName:\"personal\"}]:[]),\n  ...(state.installed?[{pluginId:id,name:\"security-auditor\",marketplaceName:\"security-auditor-local\",enabled:state.enabled!==false}]:[])];\n good({installed:entries,available:[]});\n}else if(args[1]===\"marketplace\"&&args[2]===\"list\"){\n good({marketplaces:state.market?[{name:\"security-auditor-local\",root:state.root}]:[]});\n}else if(args[1]===\"marketplace\"&&args[2]===\"add\"){\n const root=args[3];\n if(!fs.existsSync(path.join(root,\".agents/plugins/marketplace.json\")))process.exit(2);\n state.market=true;state.root=root;good({marketplaceName:\"security-auditor-local\"});\n}else if(args[1]===\"marketplace\"&&args[2]===\"remove\"){\n state.market=false;good({success:true});\n}else if(args[1]===\"add\"){\n if(state.failAddOnce){state.failAddOnce=false;save();process.exit(9);}\n if(!state.market||!fs.existsSync(path.join(state.root,\"plugins/security-auditor/skills/security-audit/SKILL.md\")))process.exit(7);\n state.installed=true;\n good({pluginId:id,installedPath:path.join(state.root,\"plugins/security-auditor\")});\n}else if(args[1]===\"remove\"){\n state.installed=false;good({pluginId:id});\n}else process.exit(4);\n";

test("dry run never writes and initial install is idempotent, scoped and removable",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  const dry=f.run("Install",["-DryRun"]);assert.equal(dry.status,0,dry.stderr);
  await assert.rejects(access(f.root));
  const first=f.run("Install");assert.equal(first.status,0,first.stderr+" "+first.stdout);
  const state=JSON.parse(await readFile(f.state,"utf8"));
  assert.equal(state.installed,true);assert.equal(state.other,true);
  for(const d of ["rules","schemas","agents","references",".codex-plugin","skills/security-internal-verifier","skills/security-internal-inventory/SKILL.md","schemas/surface-inventory.lines.md","skills/security-scanner/SKILL.md"]){
   await access(join(f.root,"plugins/security-auditor",d));
  }
  const second=f.run("Install");assert.equal(second.status,0,second.stderr);
  assert.match(second.stdout,/Already installed/);
  const status=f.run("Status");assert.equal(status.status,0,status.stderr);
  const remove=f.run("Uninstall");assert.equal(remove.status,0,remove.stderr);
  const after=JSON.parse(await readFile(f.state,"utf8"));
  assert.equal(after.installed,false);assert.equal(after.other,true);
 }finally{await f.close();}
});
test("failure during Update preserves previous package and CLI installation",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  assert.equal(f.run("Install").status,0);
  const role=join(f.root,"plugins/security-auditor/skills/security-internal-files/SKILL.md");
  await appendFile(role,"\nOld valid installed version marker\n");
  const original=await readFile(role,"utf8");
  const state=JSON.parse(await readFile(f.state,"utf8"));state.failAddOnce=true;
  await writeFile(f.state,JSON.stringify(state));
  const result=f.run("Update");
  assert.notEqual(result.status,0,"Update unexpectedly reported success");
  assert.equal(await readFile(role,"utf8"),original);
  assert.equal(JSON.parse(await readFile(f.state,"utf8")).installed,true);
 }finally{await f.close();}
});
test("legacy package missing a newly required schema can be updated, even after a failed attempt",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  const first=f.run("Install");assert.equal(first.status,0,first.stderr);
  const schema=join(f.root,"plugins/security-auditor/schemas/surface-inventory.lines.md");
  await rm(schema);
  const status=f.run("Status");assert.equal(status.status,0,status.stderr);
  assert.match(status.stdout,/PackagePresent\s*:\s*True/);
  assert.match(status.stdout,/PackageValid\s*:\s*False/);
  assert.match(status.stdout.replace(/\s+/g,""),/surface-inventory\.lines\.md/);
  const state=JSON.parse(await readFile(f.state,"utf8"));state.failAddOnce=true;
  await writeFile(f.state,JSON.stringify(state));
  const failed=f.run("Update");assert.notEqual(failed.status,0,"Expected simulated CLI failure");
  await assert.rejects(access(schema),"Rollback must preserve the exact incomplete old version");
  assert.equal(JSON.parse(await readFile(f.state,"utf8")).installed,true);
  const update=f.run("Update");assert.equal(update.status,0,update.stderr+" "+update.stdout);
  await access(schema);
  const ready=f.run("Status");assert.equal(ready.status,0,ready.stderr);
  assert.match(ready.stdout,/PackageValid\s*:\s*True/);
 }finally{await f.close();}
});
test("a legacy package missing a required directory can still be inspected and uninstalled",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  assert.equal(f.run("Install").status,0);
  await rm(join(f.root,"plugins/security-auditor/references"),{recursive:true});
  const status=f.run("Status");assert.equal(status.status,0,status.stderr);
  assert.match(status.stdout,/PackageValid\s*:\s*False/);
  const uninstall=f.run("Uninstall");assert.equal(uninstall.status,0,uninstall.stderr);
  assert.equal(JSON.parse(await readFile(f.state,"utf8")).installed,false);
 }finally{await f.close();}
});

test("unowned install root and linked path are refused",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  await mkdir(f.root,{recursive:true});
  await writeFile(join(f.root,"some-other-file"),"must survive");
  const conflict=f.run("Install");
  assert.notEqual(conflict.status,0);
  assert.equal(await readFile(join(f.root,"some-other-file"),"utf8"),"must survive");
  await rm(f.root,{recursive:true,force:true});
  await symlink(f.dir,f.root);
  const link=f.run("Install");
  assert.notEqual(link.status,0);
 }finally{await f.close();}
});
test("incomplete source package fails before touching installation",{skip:!pwsh},async()=>{
 const f=await fixture();
 try{
  const partial=join(f.dir,"source");
  await mkdir(join(partial,"scripts"),{recursive:true});
  await cp(src,join(partial,"scripts/Install-LocalPlugin.ps1"));
  for(const d of [".codex-plugin","skills","rules","schemas","agents","references"])
    await cp(resolve(d),join(partial,d),{recursive:true});
  await rm(join(partial,"skills/security-internal-files/SKILL.md"));
  const result=f.run("Install",[],join(partial,"scripts/Install-LocalPlugin.ps1"));
  assert.notEqual(result.status,0);
  await assert.rejects(access(f.root));
 }finally{await f.close();}
});

test("installed-but-disabled plugin is not reported as ready", {skip:!pwsh}, async()=>{
 const f=await fixture();
 try {
  assert.equal(f.run("Install").status,0);
  const state=JSON.parse(await readFile(f.state,"utf8"));state.enabled=false;
  await writeFile(f.state,JSON.stringify(state));
  const status=f.run("Status");assert.equal(status.status,0,status.stderr);
  assert.match(status.stdout.replace(/\x1b\[[0-9;]*m/g,""),/PluginEnabled\s*:\s*False/);
  const reinstall=f.run("Install");assert.notEqual(reinstall.status,0);
  assert.match(reinstall.stderr+reinstall.stdout,/disabled/);
 } finally {await f.close();}
});
test("conflicting marketplace name cannot be removed or overwritten", {skip:!pwsh}, async()=>{
 const f=await fixture();
 try {
  assert.equal(f.run("Install").status,0);
  const state=JSON.parse(await readFile(f.state,"utf8"));state.root=join(f.dir,"foreign");
  await writeFile(f.state,JSON.stringify(state));
  const update=f.run("Update");assert.notEqual(update.status,0);
  const remove=f.run("Uninstall");assert.notEqual(remove.status,0);
  await access(join(f.root,"plugins/security-auditor/skills/security-audit/SKILL.md"));
  assert.equal(JSON.parse(await readFile(f.state,"utf8")).installed,true);
 } finally {await f.close();}
});
