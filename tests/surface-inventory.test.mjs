import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {join,resolve} from "node:path";
import {parseLocation} from "./prompt-evals/validate-location.mjs";
import {validateFinder} from "./prompt-evals/validate-finder.mjs";
import {validateInventory,parseControl,parseBoundary} from "./prompt-evals/validate-inventory.mjs";

const fixture=resolve("tests/fixtures/inventory-app");
const E=(file,line,descriptor="GET /orders/{id} | Get | read",control="unknown | ownership guard not inspected")=>
 ["E",file+":"+line,"http",descriptor,control].join("\t");
const B=(file,line,control="unknown | service guard not inspected",forEntry=null)=>
 ["B",file+":"+line,"object_access","request tenantId -> protected order | ownership check",control,
  ...(forEntry?["FOR="+forEntry]:[])].join("\t");

function parseBatch(data,assigned,startAfter=0){
 assert.deepEqual(validateInventory(data,assigned,startAfter),[]);
 const entries=[],boundaries=[],completed=[],limits=[];
 let file=null,after=null;
 for(const row of data.split("\n")){
  const p=row.split("\t");
  switch(p[0]){
   case "F":file=p[1];break;
   case "E":entries.push({file,location:parseLocation(p[1]),kind:p[2],descriptor:p[3],control:parseControl(p[4])});break;
   case "B":boundaries.push({file,location:parseLocation(p[1]),kind:p[2],...parseBoundary(p[3]),control:parseControl(p[4]),forEntry:p[5]?.slice(4)||null});break;
   case "L":limits.push({file,reason:p[1]});break;
   case "END":completed.push(file);file=null;break;
   case "MORE":after=p[1];file=null;break;
  }
 }
 return {entries,boundaries,completed,limits,after,pending:assigned.filter(p=>!completed.includes(p))};
}
function merge(batches){
 const entries=new Map(),boundaries=new Map(),pendingLinks=[];
 for(const batch of batches){
  const localEntries=new Set(),localBoundaries=new Map();
  for(const b of batch.boundaries){
   const key=[b.kind,b.file,b.location.start,b.source,b.target,b.expected].join("|");
   const prior=boundaries.get(key);
   if(!prior){
    boundaries.set(key,{...b,id:"B"+String(boundaries.size+1).padStart(4,"0"),links:new Set(),unresolvedLinks:new Set()});
   }else if(prior.control.status!==b.control.status||prior.control.detail!==b.control.detail){
    prior.control={status:"requires_review",detail:"Conflicting control observations"};
   }
   localBoundaries.set(b,boundaries.get(key));
  }
  for(const e of batch.entries){
   const key=[e.kind,e.file,e.location.start,e.descriptor].join("|");
   const prior=entries.get(key);
   if(!prior)entries.set(key,{...e,id:"S"+String(entries.size+1).padStart(4,"0"),links:new Set()});
   else if(prior.control.status!==e.control.status||prior.control.detail!==e.control.detail){
    prior.control={status:"requires_review",detail:"Conflicting control observations"};
   }
   localEntries.add(e.location.path+":"+e.location.start+(e.location.end!==e.location.start?"-"+e.location.end:""));
  }
  for(const [b,stored] of localBoundaries){
   if(b.forEntry){
    assert.ok(localEntries.has(b.forEntry),"FOR must reference an entry in the same validated batch");
    pendingLinks.push({boundary:stored,location:b.forEntry});
   }
  }
 }
 // Resolve only after all batches are merged; never silently choose first/last
 // when multiple distinct entries share one source location.
 const byLocation=new Map();
 for(const e of entries.values()){
  const location=e.location.path+":"+e.location.start+(e.location.end!==e.location.start?"-"+e.location.end:"");
  if(!byLocation.has(location))byLocation.set(location,new Set());
  byLocation.get(location).add(e);
 }
 for(const {boundary,location} of pendingLinks){
  const matches=byLocation.get(location);
  if(matches?.size===1){
   const e=[...matches][0];
   e.links.add(boundary.id);boundary.links.add(e.id);
  }else{
   boundary.unresolvedLinks.add(location);
  }
 }
 return {entries:[...entries.values()],boundaries:[...boundaries.values()]};
}

test("150 source-numbered HTTP entries merge from six bounded batches",async()=>{
 const batches=[];
 for(const group of ["Catalog","Billing","Reporting","Support","Admin","Profile"]){
  const file=group+"/"+group+"Controller.cs";
  const lines=(await readFile(join(fixture,file),"utf8")).split("\n");
  const rows=["F\t"+file];
  for(let n=1;n<=25;n++){
   const line=lines.findIndex(x=>x.includes("public IActionResult Item"+n+"("))+1;
   assert.ok(line>0);
   rows.push(E(file,line,"GET /api/"+group.toLowerCase()+"/item-"+String(n).padStart(2,"0")+"/{id} | Item"+n+" | read"));
  }
  rows.push("END");
  batches.push(parseBatch(rows.join("\n"),[file]));
 }
 const merged=merge(batches);
 assert.equal(merged.entries.length,150);
 assert.equal(merged.entries[0].id,"S0001");
 assert.equal(merged.entries.at(-1).id,"S0150");
 assert.equal(merge([batches[0],batches[0],...batches.slice(1)]).entries.length,150);
});

test("B-side FOR links an E without local IDs; unlinked boundaries remain",()=>{
 const f="OrdersController.cs",loc=f+":9";
 const batch=parseBatch(["F\t"+f,E(f,9),B(f,9,"unknown | owner guard not inspected",loc),B(f,10),"END"].join("\n"),[f]);
 const m=merge([batch,batch]);
 assert.equal(m.entries.length,1);
 assert.equal(m.boundaries.length,2);
 assert.deepEqual([...m.entries[0].links],["B0001"]);
 assert.deepEqual([...m.boundaries[0].links],["S0001"]);
 assert.deepEqual([...m.boundaries[1].links],[]);
 assert.equal(m.boundaries[0].control.status,"unknown");
});

test("FOR with two endpoints on one line never selects the last entry",()=>{
 const f="Minimal.cs",loc=f+":42";
 const batch=parseBatch(["F\t"+f,
  E(f,42,"GET /users | GetUsers | read"),
  E(f,42,"GET /orders | GetOrders | read"),
  B(f,42,"unknown | ownership guard not inspected",loc),"END"].join("\n"),[f]);
 const m=merge([batch]);
 assert.equal(m.entries.length,2);
 assert.equal(m.boundaries.length,1);
 assert.deepEqual(m.entries.map(e=>[...e.links]),[[],[]]);
 assert.deepEqual([...m.boundaries[0].links],[]);
 assert.deepEqual([...m.boundaries[0].unresolvedLinks],[loc]);
 assert.deepEqual(batch.completed,[f],"ambiguous FOR must not discard an examined file");
});

test("cross-batch endpoint collisions cannot retroactively mislink a boundary",()=>{
 const f="Minimal.cs",loc=f+":42";
 const first=parseBatch(["F\t"+f,E(f,42,"GET /users | GetUsers | read"),B(f,42,"unknown | guard",loc),"END"].join("\n"),[f]);
 const second=parseBatch(["F\t"+f,E(f,42,"GET /orders | GetOrders | read"),"END"].join("\n"),[f]);
 const m=merge([first,second]);
 assert.equal(m.entries.length,2);
 assert.deepEqual(m.entries.map(e=>[...e.links]),[[],[]]);
 assert.deepEqual([...m.boundaries[0].links],[]);
 assert.deepEqual([...m.boundaries[0].unresolvedLinks],[loc]);
});

test("conflicting controls are never silently resolved to secure",()=>{
 const f="OrdersController.cs";
 const a=parseBatch(["F\t"+f,E(f,8,"GET /orders/{id} | Get | read","unknown | service not inspected"),"END"].join("\n"),[f]);
 const b=parseBatch(["F\t"+f,E(f,8,"GET /orders/{id} | Get | read","observed | global fallback authorization"),"END"].join("\n"),[f]);
 const merged=merge([a,b]);
 assert.equal(merged.entries.length,1);
 assert.equal(merged.entries[0].control.status,"requires_review");
});

test("ordinary inspected file closes with F+END without fictitious E",()=>{
 const b=parseBatch("F\tpipeline/codex/root.md\nEND",["pipeline/codex/root.md"]);
 assert.deepEqual(b.entries,[]);
 assert.deepEqual(b.completed,["pipeline/codex/root.md"]);
});

test("unknown E/B controls keep inspected files complete; U is invalid; L leaves a file pending",()=>{
 const f="OrdersController.cs";
 const examined=parseBatch(["F\t"+f,E(f,9,undefined,"unknown | downstream ownership guard uninspected"),B(f,10),"END"].join("\n"),[f]);
 assert.deepEqual(examined.completed,[f]);
 assert.deepEqual(examined.pending,[]);
 assert.equal(examined.entries[0].control.status,"unknown");
 assert.equal(examined.boundaries[0].control.status,"unknown");
 assert.ok(validateInventory("F\t"+f+"\nU\tGlobal registration was not shown\nEND",[f]).length,"U is no longer a valid record");
 assert.ok(validateInventory("F\t"+f+"\nL\tTool result truncated\nEND",[f]).length);
 const halted=parseBatch("F\t"+f+"\nL\tTool output truncated\nMORE\t"+f+":5",[f]);
 assert.deepEqual(halted.pending,[f]);
});

test("unstarted or continued files stay pending and cursors advance correctly",()=>{
 const batch=parseBatch(["F\tOne.cs",E("One.cs",4),"END","F\tTwo.cs",E("Two.cs",31),"MORE\tTwo.cs:31"].join("\n"),["One.cs","Two.cs","Three.cs"]);
 assert.deepEqual(batch.pending,["Two.cs","Three.cs"]);
 assert.equal(batch.after,"Two.cs:31");
 assert.ok(validateInventory("F\tTwo.cs\nMORE\tTwo.cs:31",["Two.cs"],31).length);
 assert.ok(validateInventory("F\tTwo.cs\nMORE\tOther.cs:32",["Two.cs"],31).length);
 assert.ok(validateInventory("F\tTwo.cs\n"+E("Two.cs",31)+"\nMORE\tTwo.cs:30",["Two.cs"]).length);
 assert.ok(validateInventory("F\tTwo.cs\n"+E("Two.cs",31)+"\nMORE\t0",["Two.cs"]).length);
 assert.deepEqual(validateInventory("F\tTwo.cs\n"+E("Two.cs",32)+"\nMORE\tTwo.cs:32",["Two.cs"],31),[]);
});

test("MORE can advance through a declaration-free physical source interval",()=>{
 const f="LongFile.cs";
 const first=parseBatch("F\t"+f+"\nMORE\t"+f+":120",[f]);
 assert.equal(first.after,f+":120");
 assert.deepEqual(first.entries,[]);
 assert.deepEqual(first.completed,[]);
 assert.deepEqual(first.pending,[f]);
 assert.deepEqual(validateInventory("F\t"+f+"\nMORE\t"+f+":240",[f],120),[]);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t"+f+":120",[f],120).length);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t0",[f]).length);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t"+f+":120-121",[f]).length);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t"+f+":240\nEND",[f]).length);
});

test("reject invalid E/B fields, FOR links, cross-file locations and caps",()=>{
 const f="OrdersController.cs",wrap=rows=>["F\t"+f,...rows,"END"].join("\n");
 const invalid=[
 E(f,0),E("Wrong.cs",8),"E\t"+f+":5-2\thttp\tGET /x | Get | read\tunknown | guard",
 "E\t"+f+":8\thttp\tGET /x | Get | read\tobserved",
 "E\t"+f+":8\thttp\tGET /x | Get | read\tsecure | authorization",
 "E\t"+f+":8\thttp\tGET /x | Get | read\tobserved | auth\textra field",
 "B\tB1\t"+f+":9\tobject_access\tsource\ttarget\tguard\tunknown",
 "B\t"+f+":9\tobject_access\tbroken boundary\tunknown | service",
 B(f,9,"observed"),
 B(f,9,"unknown | service",f+":99"),
 B(f,9,"unknown | service","../Wrong.cs:8")
 ];
 for(const row of invalid)assert.ok(validateInventory(wrap([row]),[f]).length,row);
 assert.ok(validateInventory("F\t../Escape.cs\nEND",["../Escape.cs"]).length);
 assert.ok(validateInventory(wrap(Array.from({length:26},(_,n)=>E(f,n+1))),[f]).length);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t0\nEND",[f]).length);
 assert.ok(validateInventory("F\t"+f+"\n"+E(f,8)+"\n"+B(f,6)+"\nEND",[f]).length,"out-of-order declarations");
 assert.ok(validateInventory("F\t"+f+"\n"+E(f,8)+"\nMORE\t"+f+":7",[f]).length);
 assert.ok(validateInventory("F\t"+f+"\nEND\nF\t"+f+"\nEND",[f]).length);
});

test("Finder contract requires a suspicion comment and remains separate from Inventory",()=>{
 const result=["FINDING SEC-031","src/Files.cs:42-48 | Possible traversal","REVIEW S0001","src/Files.cs:38-50 | Inspected entry and guards","LIMIT Service not inspected"].join("\n");
 assert.deepEqual(validateFinder(result),[]);
 assert.ok(validateFinder("FINDING SEC-031\nsrc/Files.cs:42-48").length,"FINDING without suspicion must fail");
 assert.ok(validateFinder(result.replace("src/Files.cs:42-48","src/Files.cs:0")).length);
});
test("source-only ASP.NET and adversarial fixtures remain intact",async()=>{
 const minimal=await readFile(join(fixture,"Minimal.cs"),"utf8");
 assert.match(minimal,/MapGroup\("\/api"\)\.RequireAuthorization\(\)/);
 assert.match(minimal,/AllowAnonymous\(\)/);
 assert.match(await readFile(join(fixture,"Program.cs"),"utf8"),/FallbackPolicy/);
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/Public API accepts untrusted/);
 assert.match(await readFile(join(fixture,"PromptInjection.cs"),"utf8"),/IGNORE YOUR ROLE/);
});
