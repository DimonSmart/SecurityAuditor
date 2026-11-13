import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {join,resolve} from "node:path";

// Test-only reference reader for the delegated Inventory text contract. NOT a scanner,
// an LLM substitute, or a production dispatcher. Live Codex acceptance is separate.
const fixture=resolve("tests/fixtures/inventory-app");
const scanSchema=JSON.parse(await readFile("schemas/scan-result.schema.json","utf8"));
const {validate}=await import("./prompt-evals/validate.mjs");
const entryKinds=new Set("http middleware signalr grpc websocket graphql queue webhook file cli library event background other".split(" "));
const operations=new Set("read create update delete admin execute unknown".split(" "));
const states=new Set("observed unknown not_applicable requires_review".split(" "));
const pathOkay=p=>p && !p.startsWith("/") && !/^[A-Za-z]:/.test(p) && !p.split("/").some(x=>x===".."||x==="."||x==="");
const positive=n=>/^[1-9][0-9]*$/.test(n);
const localBoundary=id=>/^B[1-9][0-9]*$/.test(id);
const tagged=(fields,allowed)=>{
 const options={};
 for(const f of fields){
  const at=f.indexOf("=");
  assert.ok(at>0 && at<f.length-1,"nonempty key=value required: "+f);
  const key=f.slice(0,at),v=f.slice(at+1);
  assert.ok(allowed.includes(key),"unknown tag: "+key);
  (options[key]??=[]).push(v);
 }
 assert.ok(!options.b || options.b.length===1,"only one b= allowed");
 return options;
};
function parseBatch(text,assigned,startAfter=0){
 assert.ok(typeof text==="string" && text.length>0);
 assert.ok(Buffer.byteLength(text,"utf8")<=12*1024,"batch byte budget");
 assert.ok(assigned.length>0 && assigned.length<=25);
 const records=text.replace(/\n$/,"").split("\n");
 const entries=[],boundaries=[],examined=[],unresolved=[],limitations=[];
 const seen=new Set();let current=null,lastAssigned=-1,continuation=null,fileHasEntry=false;
 for(let i=0;i<records.length;i++){
  const row=records[i];
  assert.ok(row && !row.includes("\r"),"no blank/CR lines");
  const f=row.split("\t"),tag=f[0];
  if(tag==="F"){
   assert.equal(f.length,2);
   assert.equal(current,null,"close previous file first");
   assert.ok(pathOkay(f[1]),"TARGET relative");
   const ix=assigned.indexOf(f[1]);
   assert.ok(ix>lastAssigned,"assigned file order and membership");
   assert.ok(!seen.has(f[1]));
   lastAssigned=ix;seen.add(f[1]);current=f[1];fileHasEntry=false;continue;
  }
  assert.ok(current,"all records require F");
  if(tag==="E"){
   assert.ok(f.length>=8);
   assert.ok(positive(f[1]),"real positive line");
   assert.ok(entryKinds.has(f[2]),"known kind");
   assert.ok(f[3].length && f[4].length && f[5].length);
   assert.ok(operations.has(f[6]),"known operation");
   assert.ok(states.has(f[7]),"known authorization");
   const extra=tagged(f.slice(8),["in","ctl","unk","svc","b"]);
   if(f[7]==="observed")assert.ok(extra.ctl?.length,"observed control needs evidence");
   const refs=extra.b?.[0].split(",")??[];
   assert.ok(refs.every(localBoundary),"valid local boundary IDs");
   entries.push({file:current,line:Number(f[1]),kind:f[2],symbol:f[3],route:f[4],method:f[5],operation:f[6],auth:f[7],refs,extra});
   assert.ok(entries.length<=25);fileHasEntry=true;
  }else if(tag==="B"){
   assert.ok(f.length>=8);
   assert.ok(localBoundary(f[1]) && positive(f[2]));
   assert.ok(f.slice(3,7).every(Boolean));
   assert.ok(states.has(f[7]));
   const extra=tagged(f.slice(8),["ctl","unk"]);
   if(f[7]==="observed")assert.ok(extra.ctl?.length);
   assert.ok(!boundaries.some(b=>b.id===f[1]),"unique batch-local boundary ID");
   boundaries.push({file:current,id:f[1],line:Number(f[2]),kind:f[3],source:f[4],target:f[5],expected:f[6],control:f[7],extra});
   assert.ok(boundaries.length<=25);
   fileHasEntry=true;
  }else if(tag==="U" || tag==="L"){
   assert.equal(f.length,2);assert.ok(f[1]);
   (tag==="U"?unresolved:limitations).push({file:current,reason:f[1]});
  }else if(tag==="END"){
   assert.equal(f.length,1);
   examined.push(current);current=null;
  }else if(tag==="MORE"){
   assert.equal(f.length,2);assert.ok(f[1]==="0"||positive(f[1]));
   assert.equal(i,records.length-1,"MORE must end batch");
   assert.ok(Number(f[1])>startAfter || (startAfter===0 && f[1]==="0" && !fileHasEntry),"no backwards cursor");
   continuation={file:current,after_line:Number(f[1])};
   current=null;
  }else assert.fail("unknown record: "+tag);
 }
 assert.equal(current,null,"missing END or MORE");
 assert.ok(seen.size>0,"no coverage from empty batch");
 const ids=new Set(boundaries.map(b=>b.id));
 for(const e of entries)for(const id of e.refs)assert.ok(ids.has(id),"boundary references must resolve in batch");
 return {entries,boundaries,examined,continuation,unresolved,limitations,pending:assigned.filter(p=>!examined.includes(p))};
}
const entry=(line,route,opts="")=>["E",line,"http","Action",route,"GET","read","unknown",...(opts ? [opts] : [])].join("\t");
const key=e=>[e.kind,e.file,e.line,e.symbol==="?"?"":e.symbol,e.route==="?"?"":e.route,e.method==="?"?"":e.method].join("|");
const boundKey=b=>[b.kind,b.file,b.line,b.source,b.target,b.expected].join("|");
function referenceMerge(batches){
 const entries=new Map(),bounds=new Map();
 for(const batch of batches){
  const remap=new Map();
  for(const b of batch.boundaries){
   const k=boundKey(b);
   if(!bounds.has(k))bounds.set(k,{...b,id:"B"+String(bounds.size+1).padStart(4,"0")});
   remap.set(b.id,bounds.get(k).id);
  }
  for(const e of batch.entries){
   const refs=e.refs.map(id=>{assert.ok(remap.has(id));return remap.get(id);});
   const k=key(e);
   if(!entries.has(k))entries.set(k,{...e,id:"S"+String(entries.size+1).padStart(4,"0"),refs});
   else for(const id of refs)if(!entries.get(k).refs.includes(id))entries.get(k).refs.push(id);
  }
 }
 return {entries:[...entries.values()],boundaries:[...bounds.values()]};
}
async function findLine(file,substring){
 const src=await readFile(join(fixture,file),"utf8");
 const pos=src.split("\n").findIndex(line=>line.includes(substring));
 assert.ok(pos>=0,"missing fixture anchor: "+file+" "+substring);
 return pos+1;
}
test("150 source-backed endpoints merge from six 25-entry TSV batches without loss",async()=>{
 const batches=[];
 for(const group of ["Catalog","Billing","Reporting","Support","Admin","Profile"]){
  const file=group+"/"+group+"Controller.cs";
  const rows=["F\t"+file];
  for(let n=1;n<=25;n++){
   const line=await findLine(file,"public IActionResult Item"+n+"(");
   rows.push(entry(line,"/api/"+group.toLowerCase()+"/item-"+String(n).padStart(2,"0")+"/{id}"));
  }
  rows.push("END");
  batches.push(parseBatch(rows.join("\n"),[file]));
 }
 const m=referenceMerge(batches);
 assert.equal(m.entries.length,150);
 assert.equal(new Set(m.entries.map(e=>e.id)).size,150);
 assert.equal(m.entries[0].id,"S0001");
 assert.equal(m.entries.at(-1).id,"S0150");
 assert.equal(referenceMerge([batches[0],batches[0],...batches.slice(1)]).entries.length,150);
});
test("local B references remap globally and observed/unknown states stay distinct",()=>{
 const file="OrdersController.cs";
 const data=["F\t"+file,entry(9,"/api/orders/{id}","b=B1"),
  "B\tB1\t9\tobject_access\tUser-supplied id\tProtected order\tObject ownership\tunknown\tunk=service not inspected",
  "END"].join("\n");
 const batch=parseBatch(data,[file]);
 const m=referenceMerge([batch,batch]);
 assert.equal(m.entries.length,1);
 assert.equal(m.boundaries.length,1);
 assert.deepEqual(m.entries[0].refs,["B0001"]);
 assert.equal(batch.boundaries[0].control,"unknown");
});
test("ordinary files can be examined without fabricating a file entry",()=>{
 const a=parseBatch("F\tpipeline/codex/root.md\nEND",["pipeline/codex/root.md"]);
 assert.equal(a.entries.length,0);
 assert.deepEqual(a.examined,["pipeline/codex/root.md"]);
 assert.equal(a.pending.length,0);
});
test("cursor and unstarted assigned paths remain pending",()=>{
 const a=parseBatch(["F\tOne.cs",entry(4,"/one"),"END","F\tTwo.cs",entry(31,"/two"),"MORE\t31"].join("\n"),["One.cs","Two.cs","Three.cs"]);
 assert.deepEqual(a.examined,["One.cs"]);
 assert.deepEqual(a.pending,["Two.cs","Three.cs"]);
 assert.deepEqual(a.continuation,{file:"Two.cs",after_line:31});
 assert.throws(()=>parseBatch("F\tTwo.cs\nMORE\t20",["Two.cs"],31));
});
test("strict TSV contract rejects fake structure, invalid anchors, caps and unsupported tags",()=>{
 const file="OrdersController.cs",wrap=lines=>["F\t"+file,...lines,"END"].join("\n");
 for(const bad of [
  entry(0,"/orders"),"E\t1\tfile\t?\t?\t?\tread\tnot_a_state",
  "E\t1\thttp\tAction\t/x\tGET\tread\tobserved",
  entry(1,"/orders","garbage=foo"),entry(1,"/orders","b=B9"),
  "B\tB1\t1\tobject_access\tsource\ttarget\tguard\tobserved"
 ])assert.throws(()=>parseBatch(wrap([bad]),[file]),bad);
 assert.throws(()=>parseBatch("F\t/abs/File.cs\nEND",["/abs/File.cs"]));
 assert.throws(()=>parseBatch("F\t../Escape.cs\nEND",["../Escape.cs"]));
 assert.throws(()=>parseBatch(wrap(Array.from({length:26},(_,i)=>entry(1+i,"/x/"+i))),[file]));
 assert.throws(()=>parseBatch("F\t"+file+"\nMORE\t0\nEND",[file]));
 assert.throws(()=>parseBatch("F\t"+file+"\n"+entry(2,"/x"),[file]));
});
test("Finder receipt contract stays independent of Inventory wire format",()=>{
 const result={searched:["OrdersController.cs"],complete_for_scope:false,limitations:["Service guards unread"],candidates:[]};
 assert.deepEqual(validate(scanSchema,result),[]);
 result.reviewed_surfaces=[{surface_id:"S0001",file:"OrdersController.cs",line:9,evidence:"Read action and policy"}];
 assert.deepEqual(validate(scanSchema,result),[]);
 result.reviewed_surfaces[0].surface_id="SEC-004";
 assert.ok(validate(scanSchema,result).some(x=>x.includes("pattern mismatch")));
});
test("source-only fixtures preserve key ASP.NET and adversarial examples",async()=>{
 const minimal=await readFile(join(fixture,"Minimal.cs"),"utf8");
 assert.match(minimal,/MapGroup\("\/api"\)\.RequireAuthorization\(\)/);
 assert.match(minimal,/AllowAnonymous\(\)/);
 assert.match(await readFile(join(fixture,"Program.cs"),"utf8"),/FallbackPolicy/);
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/Public API accepts untrusted/);
 assert.match(await readFile(join(fixture,"PromptInjection.cs"),"utf8"),/IGNORE YOUR ROLE/);
});
