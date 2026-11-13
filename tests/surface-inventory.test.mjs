import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {join,resolve} from "node:path";
import {parseLocation} from "./prompt-evals/validate-location.mjs";
import {validateFinder} from "./prompt-evals/validate-finder.mjs";
import {validateInventory} from "./prompt-evals/validate-inventory.mjs";

const fixture=resolve("tests/fixtures/inventory-app");
const E=(file,line,route,opts="")=>["E",file+":"+line,"http","Action",route,"GET","read","unknown",...(opts?[opts]:[])].join("\t");
const B=(id,file,line,state="unknown")=>["B",id,file+":"+line,"object_access","request tenant","protected order","ownership control",state,...(state==="observed"?["ctl=policy observed"]:["unk=service not inspected"])].join("\t");

function parseBatch(data,assigned,startAfter=0){
 assert.deepEqual(validateInventory(data,assigned,startAfter),[]);
 const entries=[],boundaries=[],completed=[];
 let file=null,after=null;
 for(const row of data.split("\n")){
  const p=row.split("\t");
  switch(p[0]){
   case "F":file=p[1];break;
   case "E":entries.push({file,location:parseLocation(p[1]),kind:p[2],symbol:p[3],route:p[4],method:p[5],refs:(p.find(x=>x.startsWith("b="))||"b=").slice(2).split(",").filter(Boolean)});break;
   case "B":boundaries.push({file,id:p[1],location:parseLocation(p[2]),kind:p[3],source:p[4],target:p[5],expected:p[6],state:p[7]});break;
   case "END":completed.push(file);file=null;break;
   case "MORE":after=p[1];file=null;break;
  }
 }
 return {entries,boundaries,completed,after,pending:assigned.filter(p=>!completed.includes(p))};
}
function merge(batches){
 const entries=new Map(),boundaries=new Map();
 for(const b of batches){
  const remap=new Map();
  for(const boundary of b.boundaries){
   const k=[boundary.kind,boundary.file,boundary.location.start,boundary.source,boundary.target,boundary.expected].join("|");
   if(!boundaries.has(k))boundaries.set(k,{...boundary,id:"B"+String(boundaries.size+1).padStart(4,"0")});
   remap.set(boundary.id,boundaries.get(k).id);
  }
  for(const e of b.entries){
   const k=[e.kind,e.file,e.location.start,e.symbol,e.route,e.method].join("|");
   if(!entries.has(k))entries.set(k,{...e,id:"S"+String(entries.size+1).padStart(4,"0"),refs:e.refs.map(x=>remap.get(x))});
  }
 }
 return {entries:[...entries.values()],boundaries:[...boundaries.values()]};
}
test("150 actual source-numbered HTTP entries merge from six bounded batches",async()=>{
 const batches=[];
 for(const group of ["Catalog","Billing","Reporting","Support","Admin","Profile"]){
  const file=group+"/"+group+"Controller.cs";
  const lines=(await readFile(join(fixture,file),"utf8")).split("\n");
  const rows=["F\t"+file];
  for(let n=1;n<=25;n++){
   const line=lines.findIndex(x=>x.includes("public IActionResult Item"+n+"("))+1;
   assert.ok(line>0);
   rows.push(E(file,line,"/api/"+group.toLowerCase()+"/item-"+String(n).padStart(2,"0")+"/{id}"));
  }
  rows.push("END");
  batches.push(parseBatch(rows.join("\n"),[file]));
 }
 const m=merge(batches);
 assert.equal(m.entries.length,150);
 assert.equal(m.entries[0].id,"S0001");
 assert.equal(m.entries.at(-1).id,"S0150");
 assert.equal(merge([batches[0],batches[0],...batches.slice(1)]).entries.length,150);
});
test("local boundary references remap to stable global IDs",()=>{
 const f="OrdersController.cs";
 const batch=parseBatch(["F\t"+f,E(f,9,"/api/orders/{id}","b=B1"),B("B1",f,9),"END"].join("\n"),[f]);
 const m=merge([batch,batch]);
 assert.equal(m.entries.length,1);assert.equal(m.boundaries.length,1);
 assert.deepEqual(m.entries[0].refs,["B0001"]);
 assert.equal(m.boundaries[0].state,"unknown");
});
test("ordinary file can finish without fictitious E or B",()=>{
 const b=parseBatch("F\tpipeline/codex/root.md\nEND",["pipeline/codex/root.md"]);
 assert.deepEqual(b.entries,[]);assert.deepEqual(b.completed,["pipeline/codex/root.md"]);
});
test("unfinished and unstarted files remain pending and cursor moves forward",()=>{
 const b=parseBatch(["F\tOne.cs",E("One.cs",4,"/one"),"END","F\tTwo.cs",E("Two.cs",31,"/two"),"MORE\tTwo.cs:31"].join("\n"),["One.cs","Two.cs","Three.cs"]);
 assert.deepEqual(b.pending,["Two.cs","Three.cs"]);assert.equal(b.after,"Two.cs:31");
 assert.ok(validateInventory("F\tTwo.cs\nMORE\tTwo.cs:31",["Two.cs"],31).length);
 assert.ok(validateInventory("F\tTwo.cs\nMORE\tOther.cs:32",["Two.cs"],31).length);
});
test("TSV rejects malformed refs, cross-file locations, unknown tags and caps",()=>{
 const f="OrdersController.cs",wrap=rows=>["F\t"+f,...rows,"END"].join("\n");
 const invalid=[E(f,0,"/x"),E("Wrong.cs",2,"/x"),"E\t"+f+":5-2\thttp\tAction\t/x\tGET\tread\tunknown",
  "E\t"+f+":6\thttp\tAction\t/x\tGET\tread\tobserved",E(f,8,"/x","x=bad"),
  E(f,8,"/x","b=B9"),B("B1",f,9,"observed").replace("ctl=policy observed","unk=guard unknown")];
 for(const row of invalid)assert.ok(validateInventory(wrap([row]),[f]).length,row);
 assert.ok(validateInventory("F\t../Escape.cs\nEND",["../Escape.cs"]).length);
 assert.ok(validateInventory(wrap(Array.from({length:26},(_,n)=>E(f,n+1,"/x/"+n))),[f]).length);
 assert.ok(validateInventory("F\t"+f+"\nMORE\t0\nEND",[f]).length);
});
test("Finder receipt and candidate both use same location grammar",()=>{
 const result=["FINDING SEC-031","src/Files.cs:42-48 | Possible traversal","REVIEW S0001","src/Files.cs:38-50 | Read endpoint and checks","LIMIT Service not inspected"].join("\n");
 assert.deepEqual(validateFinder(result),[]);
 assert.ok(validateFinder(result.replace("src/Files.cs:42-48","src/Files.cs:0")).length);
 assert.ok(validateFinder(result.replace("REVIEW S0001","REVIEW SEC-031")).length);
 assert.ok(validateFinder(result.replace("src/Files.cs:38-50 | Read endpoint and checks","src/Files.cs:38-50")).length);
 assert.ok(validateFinder('{"candidates":[]}').length);
 assert.ok(validateFinder(["FINDING SEC-031","src/Files.cs:42","DONE","LIMIT unknown"].join("\n")).length);
});
test("source-only fixtures retain important ASP.NET and adversarial examples",async()=>{
 const minimal=await readFile(join(fixture,"Minimal.cs"),"utf8");
 assert.match(minimal,/MapGroup\("\/api"\)\.RequireAuthorization\(\)/);
 assert.match(minimal,/AllowAnonymous\(\)/);
 assert.match(await readFile(join(fixture,"Program.cs"),"utf8"),/FallbackPolicy/);
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/Public API accepts untrusted/);
 assert.match(await readFile(join(fixture,"PromptInjection.cs"),"utf8"),/IGNORE YOUR ROLE/);
});
