import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {join,resolve} from "node:path";

// Test-only reference reader for the delegated Inventory text contract. NOT a scanner,
// an LLM substitute, or a production dispatcher. Live Codex acceptance is separate.
const fixture=resolve("tests/fixtures/inventory-app");
const {validateFinder}=await import("./prompt-evals/validate-finder.mjs");
const entryKinds=new Set("http middleware signalr grpc websocket graphql queue webhook file cli library event background other".split(" "));
const operations=new Set("read create update delete admin execute unknown".split(" "));
const states=new Set("observed unknown not_applicable requires_review".split(" "));
const pathOkay=p=>p && !p.startsWith("/") && !/^[A-Za-z]:/.test(p) && !p.split("/").some(x=>x===".."||x==="."||x==="");
const quoteOkay=q=>!!q&&q.trim().length>=5&&!/^\d+$/.test(q)&&!q.includes("...");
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
function parseBatch(text,assigned,startAfter=null){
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
   assert.ok(quoteOkay(f[1]),"distinctive quote required");
   assert.ok(entryKinds.has(f[2]),"known kind");
   assert.ok(f[3].length && f[4].length && f[5].length);
   assert.ok(operations.has(f[6]),"known operation");
   assert.ok(states.has(f[7]),"known authorization");
   const extra=tagged(f.slice(8),["in","ctl","unk","svc","b"]);
   if(f[7]==="observed")assert.ok(extra.ctl?.length,"observed control needs evidence");
   const refs=extra.b?.[0].split(",")??[];
   assert.ok(refs.every(localBoundary),"valid local boundary IDs");
   entries.push({file:current,quote:f[1],kind:f[2],symbol:f[3],route:f[4],method:f[5],operation:f[6],auth:f[7],refs,extra});
   assert.ok(entries.length<=25);fileHasEntry=true;
  }else if(tag==="B"){
   assert.ok(f.length>=8);
   assert.ok(localBoundary(f[1]) && quoteOkay(f[2]));
   assert.ok(f.slice(3,7).every(Boolean));
   assert.ok(states.has(f[7]));
   const extra=tagged(f.slice(8),["ctl","unk"]);
   if(f[7]==="observed")assert.ok(extra.ctl?.length);
   assert.ok(!boundaries.some(b=>b.id===f[1]),"unique batch-local boundary ID");
   boundaries.push({file:current,id:f[1],quote:f[2],kind:f[3],source:f[4],target:f[5],expected:f[6],control:f[7],extra});
   assert.ok(boundaries.length<=25);
   fileHasEntry=true;
  }else if(tag==="U" || tag==="L"){
   assert.equal(f.length,2);assert.ok(f[1]);
   (tag==="U"?unresolved:limitations).push({file:current,reason:f[1]});
  }else if(tag==="END"){
   assert.equal(f.length,1);
   examined.push(current);current=null;
  }else if(tag==="MORE"){
   assert.equal(f.length,2);assert.ok(f[1]==="0"||quoteOkay(f[1]));
   assert.equal(i,records.length-1,"MORE must end batch");
   assert.ok(f[1]!==startAfter && (f[1]!=="0"||!fileHasEntry),"no repeated/invalid cursor");
   continuation={file:current,after_quote:f[1]};
   current=null;
  }else assert.fail("unknown record: "+tag);
 }
 assert.equal(current,null,"missing END or MORE");
 assert.ok(seen.size>0,"no coverage from empty batch");
 const ids=new Set(boundaries.map(b=>b.id));
 for(const e of entries)for(const id of e.refs)assert.ok(ids.has(id),"boundary references must resolve in batch");
 return {entries,boundaries,examined,continuation,unresolved,limitations,pending:assigned.filter(p=>!examined.includes(p))};
}
const entry=(quote,route,opts="")=>["E",typeof quote==="number"?"public void Action"+quote+"()":quote,"http","Action",route,"GET","read","unknown",...(opts ? [opts] : [])].join("\t");
const key=e=>[e.kind,e.file,e.quote,e.symbol==="?"?"":e.symbol,e.route==="?"?"":e.route,e.method==="?"?"":e.method].join("|");
const boundKey=b=>[b.kind,b.file,b.quote,b.source,b.target,b.expected].join("|");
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
async function findQuote(file,substring){
 const src=await readFile(join(fixture,file),"utf8");
 const lines=src.split("\n");
 const pos=lines.findIndex(line=>line.includes(substring));
 assert.ok(pos>=0,"missing fixture anchor: "+file+" "+substring);
 return lines[pos].trim();
}
test("150 source-backed endpoints merge from six 25-entry TSV batches without loss",async()=>{
 const batches=[];
 for(const group of ["Catalog","Billing","Reporting","Support","Admin","Profile"]){
  const file=group+"/"+group+"Controller.cs";
  const rows=["F\t"+file];
  for(let n=1;n<=25;n++){
   const quote=await findQuote(file,"public IActionResult Item"+n+"(");
   rows.push(entry(quote,"/api/"+group.toLowerCase()+"/item-"+String(n).padStart(2,"0")+"/{id}"));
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
  "B\tB1\tvar order = service.Get(id)\tobject_access\tUser-supplied id\tProtected order\tObject ownership\tunknown\tunk=service not inspected",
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
 const a=parseBatch(["F\tOne.cs",entry(4,"/one"),"END","F\tTwo.cs",entry(31,"/two"),"MORE\tpublic void Action31()"].join("\n"),["One.cs","Two.cs","Three.cs"]);
 assert.deepEqual(a.examined,["One.cs"]);
 assert.deepEqual(a.pending,["Two.cs","Three.cs"]);
 assert.deepEqual(a.continuation,{file:"Two.cs",after_quote:"public void Action31()"});
 assert.throws(()=>parseBatch("F\tTwo.cs\nMORE\tpublic void Action31()",["Two.cs"],"public void Action31()"));
});
test("strict TSV contract rejects fake structure, invalid anchors, caps and unsupported tags",()=>{
 const file="OrdersController.cs",wrap=lines=>["F\t"+file,...lines,"END"].join("\n");
 for(const bad of [
  entry("","/orders"),"E\tpublic void Bad()\tfile\t?\t?\t?\tread\tnot_a_state",
  "E\tpublic void Bad()\thttp\tAction\t/x\tGET\tread\tobserved",
  entry(1,"/orders","garbage=foo"),entry(1,"/orders","b=B9"),
  "B\tB1\tvar order = service.Get(id)\tobject_access\tsource\ttarget\tguard\tobserved"
 ])assert.throws(()=>parseBatch(wrap([bad]),[file]),bad);
 assert.throws(()=>parseBatch("F\t/abs/File.cs\nEND",["/abs/File.cs"]));
 assert.throws(()=>parseBatch("F\t../Escape.cs\nEND",["../Escape.cs"]));
 assert.throws(()=>parseBatch(wrap(Array.from({length:26},(_,i)=>entry(1+i,"/x/"+i))),[file]));
 assert.throws(()=>parseBatch("F\t"+file+"\nMORE\t0\nEND",[file]));
 assert.throws(()=>parseBatch("F\t"+file+"\n"+entry(2,"/x"),[file]));
});
test("Finder quote-and-review protocol is independent of Inventory wire format",()=>{
 const result=["REVIEW S0001","FILE OrdersController.cs","WHY Inspected endpoint and ownership flow","CODE public IActionResult Get(int id)","LIMIT Service guards not inspected","NO_FINDINGS"].join("\n");
 assert.deepEqual(validateFinder(result),[]);
 assert.ok(validateFinder(result.replace("REVIEW S0001","REVIEW SEC-004")).length);
 assert.ok(validateFinder('{"candidates":[]}').length);
 assert.ok(validateFinder(["FINDING SEC-031","FILE ../Escape.cs","WHY Risk","CODE Path.Combine(root, name)"].join("\n")).length);
 assert.ok(validateFinder(["FINDING SEC-031","FILE File.cs","WHY Risk","CODE Path.Combine(root, name)","DONE","LIMIT More files"].join("\n")).length);
});

test("source-only fixtures preserve key ASP.NET and adversarial examples",async()=>{
 const minimal=await readFile(join(fixture,"Minimal.cs"),"utf8");
 assert.match(minimal,/MapGroup\("\/api"\)\.RequireAuthorization\(\)/);
 assert.match(minimal,/AllowAnonymous\(\)/);
 assert.match(await readFile(join(fixture,"Program.cs"),"utf8"),/FallbackPolicy/);
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/Public API accepts untrusted/);
 assert.match(await readFile(join(fixture,"PromptInjection.cs"),"utf8"),/IGNORE YOUR ROLE/);
});
