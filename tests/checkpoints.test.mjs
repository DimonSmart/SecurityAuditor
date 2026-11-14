// Mechanical persistence tests only. Native Codex/LLM acceptance is manual.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const tool=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../scripts/checkpoints.mjs');
const invoke=(...args)=>{
  const r=spawnSync(process.execPath,[tool,...args],{encoding:'utf8'});
  return {code:r.status,out:r.stdout,err:r.stderr};
};
function ok(...args) {
  const r=invoke(...args);
  assert.equal(r.code,0,r.err);
  return r.out;
}
function blocked(pattern,...args){
  const r=invoke(...args);
  assert.notEqual(r.code,0,'unexpected success');
  assert.match(r.err,pattern);
}
async function setup(){
  const root=await fs.mkdtemp(path.join(os.tmpdir(),'sa-checkpoint-test-'));
  const target=path.join(root,'target');
  const dir=path.join(root,'checkpoints','run');
  await fs.mkdir(target);
  await fs.writeFile(path.join(target,'A.cs'),'public class A {}\n');
  const input=path.join(root,'agent-output.txt');
  return {root,target,dir,input,cleanup:()=>fs.rm(root,{recursive:true,force:true})};
}
const init=(x,...extras)=>ok('init','--target',x.target,'--scope','.','--dir',x.dir,...extras);
const plan=(x,id,role,assignment,...extras)=>ok('plan','--dir',x.dir,'--id',id,'--role',role,'--assignment',assignment,...extras);
const start=(x,id,...extras)=>ok('start','--dir',x.dir,'--id',id,...extras);
const accept=async(x,id,result,validation='native-trace',...extras)=>{
  await fs.writeFile(x.input,result);
  return ok('accept','--dir',x.dir,'--id',id,'--input',x.input,'--validated',validation,...extras);
};

test('Inventory final result persists, survives restart, and does not relaunch',async()=>{
  const x=await setup();
  try {
    init(x,'--max-inventory-batches','1');
    plan(x,'inventory-0001','inventory','file:A.cs');
    start(x,'inventory-0001');
    await accept(x,'inventory-0001','F\tA.cs\nEND\n');
    const status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/TASK inventory-0001 inventory done/);
    blocked(/completed task/,'start','--dir',x.dir,'--id','inventory-0001');
    assert.match(status,/inventory=1\/1/);
    blocked(/can only be increased/,'resume','--dir',x.dir,'--target',x.target,'--scope','.','--max-inventory-batches','0');
  } finally {await x.cleanup();}
});

test('MORE requires an atomic, contiguous child plan; temporary files never close work',async()=>{
  const x=await setup();
  try {
    await fs.writeFile(path.join(x.target,'Long.cs'),'one\ntwo\nthree\nfour\nfive\n');
    init(x,'--max-inventory-batches','3');
    plan(x,'inventory-0001','inventory','range:Long.cs:1-2');
    start(x,'inventory-0001');
    await fs.writeFile(x.input,'F\tLong.cs\nMORE\tLong.cs:2\n');
    blocked(/MORE requires durable continuation/,'accept','--dir',x.dir,'--id','inventory-0001','--input',x.input,'--validated','native-trace');
    blocked(/continuation must start/,'accept','--dir',x.dir,'--id','inventory-0001','--input',x.input,'--validated','native-trace','--next-id','inventory-0002','--next-assignment','range:Long.cs:4-5');
    ok('accept','--dir',x.dir,'--id','inventory-0001','--input',x.input,'--validated','native-trace','--next-id','inventory-0002','--next-assignment','range:Long.cs:3-5');
    await fs.writeFile(path.join(x.dir,'results','inventory-0002.done.txt.tmp-crash'),'partial');
    let status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/TASK inventory-0002 inventory pending/);
    assert.doesNotMatch(status,/TASK inventory-0002 inventory done/);
    start(x,'inventory-0002');
    await accept(x,'inventory-0002','F\tLong.cs\nEND\n');
    status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/inventory=2\/3/);
    assert.match(status,/TASK inventory-0002 inventory done/);
  } finally {await x.cleanup();}
});

test('Premature END, fabricated completion attestation and unexpected files are rejected',async()=>{
  const x=await setup();
  try {
    await fs.writeFile(path.join(x.target,'Long.cs'),'one\ntwo\nthree\n');
    init(x);
    plan(x,'inventory-0001','inventory','range:Long.cs:1-2');
    start(x,'inventory-0001');
    await fs.writeFile(x.input,'F\tLong.cs\nEND\n');
    blocked(/END requires source EOF/,'accept','--dir',x.dir,'--id','inventory-0001','--input',x.input,'--validated','native-trace');
    await fs.writeFile(x.input,'F\tLong.cs\nMORE\tLong.cs:2\n');
    blocked(/explicitly attest/,'accept','--dir',x.dir,'--id','inventory-0001','--input',x.input,'--validated','no-trace');
    await fs.writeFile(path.join(x.dir,'results','stranger.done.txt'),'FORGED');
    blocked(/orphan/,'resume','--dir',x.dir,'--target',x.target,'--scope','.');
  } finally {await x.cleanup();}
});

test('Changes to tracked or untracked sources invalidate the whole run',async()=>{
  const x=await setup();
  try {
    init(x);
    await fs.appendFile(path.join(x.target,'A.cs'),'// changed without commit\n');
    blocked(/sources changed/,'resume','--dir',x.dir,'--target',x.target,'--scope','.');
    await fs.writeFile(path.join(x.target,'A.cs'),'public class A {}\n');
    await fs.writeFile(path.join(x.target,'New.cs'),'new untracked file\n');
    blocked(/sources changed/,'resume','--dir',x.dir,'--target',x.target,'--scope','.');
  } finally {await x.cleanup();}
});

test('Finder LIMIT retains reviewed observations but reopens task in a later wave',async()=>{
  const x=await setup();
  try {
    init(x,'--max-waves','2');
    plan(x,'finder-0001','finder','file:A.cs','--wave','1');
    start(x,'finder-0001');
    await accept(x,'finder-0001','FINDING SEC-031\nA.cs:1 | Suspicious operation\nLIMIT context missing\n');
    const status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/finder-0001 finder partial-pending/);
    const partial=await fs.readFile(path.join(x.dir,'results','finder-0001.partial-0001.txt'),'utf8');
    assert.match(partial,/FINDING SEC-031/);
    start(x,'finder-0001','--wave','2');
    await accept(x,'finder-0001','NO_FINDINGS\nDONE\n');
    assert.match(ok('resume','--dir',x.dir,'--target',x.target,'--scope','.'),/finder-0001 finder done/);
    assert.match(ok('status','--dir',x.dir,'--target',x.target,'--scope','.'),/waves=2\/2/);
  } finally {await x.cleanup();}
});

test('FullScan history sync is idempotent across interruption after verifier',async()=>{
  const x=await setup();
  try {
    const history=path.join(x.root,'findings','findings.txt');
    await fs.mkdir(path.dirname(history));
    await fs.writeFile(history,'Old.cs:99 SEC-001\n');
    init(x,'--scan-mode','FullScan','--findings-file',history,'--goal','count','--count','1');
    assert.equal(await fs.readFile(history,'utf8'),'');
    plan(x,'investigator-0001','investigator','anchor:A.cs:1');
    plan(x,'verifier-0001','verifier','anchor:A.cs:1','--parent','investigator-0001');
    start(x,'investigator-0001');
    await accept(x,'investigator-0001','STATUS suspected\nWHY Potential flow\nA.cs:1 | evidence\n','source-evidence');
    start(x,'verifier-0001');
    await accept(x,'verifier-0001','STATUS confirmed\nSEVERITY high\nWHY Proven flow\nA.cs:1 | evidence\n','source-evidence');
    let status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/NEEDS_DECISION verifier-0001/);
    const args=['decision','--dir',x.dir,'--id','verifier-0001','--key','A.cs:1 SEC-031','--outcome','confirmed','--identity','root-cause-1'];
    ok(...args);
    ok(...args);
    status=ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.match(status,/CONFIRMED_UNIQUE 1/);
    assert.doesNotMatch(status,/NEEDS_DECISION verifier-0001/);
    assert.equal(await fs.readFile(history,'utf8'),'A.cs:1 SEC-031\n');
  } finally {await x.cleanup();}
});

test('IncrementalScan keeps historical keys for deleted files and avoids duplication',async()=>{
  const x=await setup();
  try {
    const history=path.join(x.root,'history.txt');
    await fs.writeFile(history,'Removed.cs:20 SEC-006\nA.cs:1 SEC-031\n');
    init(x,'--scan-mode','IncrementalScan','--findings-file',history);
    plan(x,'investigator-0001','investigator','anchor:A.cs:1');
    start(x,'investigator-0001');
    await accept(x,'investigator-0001','STATUS not_issue\nWHY Entire claim excluded\nA.cs:1 | effective guard\n','source-evidence');
    ok('decision','--dir',x.dir,'--id','investigator-0001','--key','A.cs:1 SEC-031','--outcome','not_issue');
    ok('resume','--dir',x.dir,'--target',x.target,'--scope','.');
    assert.equal((await fs.readFile(history,'utf8')).trim().split('\n').length,2);
  } finally {await x.cleanup();}
});

test('Checkpoint and scope symlink escapes cannot be used',async(t)=>{
  if(process.platform==='win32') return t.skip('symlink permissions vary on Windows');
  const x=await setup();
  try {
    blocked(/inside TARGET/,'init','--target',x.target,'--scope','.','--dir',path.join(x.target,'checkpoints'));
    const outside=path.join(x.root,'outside');await fs.mkdir(outside);
    await fs.symlink(outside,path.join(x.target,'escape'));
    blocked(/symlink/,'init','--target',x.target,'--scope','.');
  }finally{await x.cleanup();}
});
