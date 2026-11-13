import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {join,resolve} from "node:path";
import {validate} from "./prompt-evals/validate.mjs";

// Pure fixture/contract reference tests, NOT a production scanner or an LLM semantic evaluation.
const fixture=resolve("tests/fixtures/inventory-app");
const schema=JSON.parse(await readFile("schemas/surface-inventory.schema.json","utf8"));
const scanSchema=JSON.parse(await readFile("schemas/scan-result.schema.json","utf8"));
const control=(state="unknown")=>({state,observed:[],unknowns:state==="unknown"?["Guard implementation uninspected"]:[]});
const entry=(file,line,route,related_boundaries=[])=>({
 kind:"http",file,line,symbol:"Action",route,http_method:"GET",operation:"read",inputs:["id"],
 authorization:control(),related_services:[],related_boundaries
});
const boundary=(file,line,id="B1")=>({
 id,kind:"object_access",source:"User-supplied id",target:"Protected order",file,line,
 expected_control:"Object ownership",observed_control:control(),unknowns:["Service body not inspected"]
});
const batch=(path,entries,boundaries=[],complete=true)=>({
 entries,boundaries,
 coverage:{assigned_paths:[path],examined_paths:complete?[path]:[],unexamined_paths:complete?[]:[path],
 attempted_kinds:["http"],complete_for_batch:complete,needs_next_batch:!complete,
 continuation:null,unresolved_registrations:[],limitations:complete?[]:["Further declarations pending"],
 returned_entries:entries.length,returned_boundaries:boundaries.length}
});
const valid=b=>validate(schema,b);
const key=e=>[e.kind,e.file,e.line,e.symbol??"",e.route??"",e.http_method??""].join("|");
const boundKey=b=>[b.kind,b.file,b.line,b.source,b.target,b.expected_control].join("|");
function referenceMerge(batches){
 const entries=new Map(),bounds=new Map();
 for(const batch of batches) {
  assert.deepEqual(valid(batch),[]);
  const remap=new Map();
  for(const b of batch.boundaries) {
   const k=boundKey(b);
   if(!bounds.has(k))bounds.set(k,{...b,id:"B"+String(bounds.size+1).padStart(4,"0")});
   remap.set(b.id,bounds.get(k).id);
  }
  for(const e of batch.entries){
   const k=key(e);
   const refs=e.related_boundaries.map(id=>{assert.ok(remap.has(id));return remap.get(id);});
   if(!entries.has(k))entries.set(k,{...e,id:"S"+String(entries.size+1).padStart(4,"0"),related_boundaries:refs,state:"inventory_only"});
   else for(const id of refs)if(!entries.get(k).related_boundaries.includes(id))entries.get(k).related_boundaries.push(id);
  }
 }
 return {entries:[...entries.values()],boundaries:[...bounds.values()]};
}
async function findLine(file,substring){
 const text=await readFile(join(fixture,file),"utf8");
 const pos=text.split("\n").findIndex(line=>line.includes(substring));
 assert.ok(pos>=0,"No such source declaration: "+file+" "+substring);
 return pos+1;
}
test("T1/T5: 150 real fixture endpoint anchors merge from six ≤25 batches without loss",async()=>{
 const groups=["Catalog","Billing","Reporting","Support","Admin","Profile"];
 const batches=[];
 for(const g of groups){
  const file=g+"/"+g+"Controller.cs",items=[];
  for(let n=1;n<=25;n++){
   const line=await findLine(file,"public IActionResult Item"+n+"(");
   items.push(entry(file,line,"/api/"+g.toLowerCase()+"/item-"+String(n).padStart(2,"0")+"/{id}"));
  }
  batches.push(batch(file,items));
 }
 const merged=referenceMerge(batches);
 assert.equal(merged.entries.length,150);
 assert.equal(new Set(merged.entries.map(e=>e.id)).size,150);
 assert.equal(merged.entries.at(0).id,"S0001");
 assert.equal(merged.entries.at(-1).id,"S0150");
 const repeat=referenceMerge([batches[0],batches[0],...batches.slice(1)]);
 assert.equal(repeat.entries.length,150);
});
test("T2/T3/T4: group routing and global policy snippets have real anchors; unknown object control stays unknown",async()=>{
 const minimal=await readFile(join(fixture,"Minimal.cs"),"utf8");
 assert.match(minimal,/MapGroup\("\/api"\)\.RequireAuthorization\(\)/);
 assert.match(minimal,/api\.MapGroup\("\/v1"\)/);
 assert.match(minimal,/AllowAnonymous\(\)/);
 assert.match(await readFile(join(fixture,"Program.cs"),"utf8"),/FallbackPolicy/);
 const line=await findLine("OrdersController.cs","public IActionResult Get(");
 const b=batch("OrdersController.cs",[entry("OrdersController.cs",line,"/api/orders/{orderId}",["B1"])],[boundary("OrdersController.cs",line)]);
 assert.deepEqual(valid(b),[]);
 const merged=referenceMerge([b,b]);
 assert.equal(merged.entries.length,1);
 assert.equal(merged.boundaries.length,1);
 assert.equal(merged.entries[0].related_boundaries[0],"B0001");
 assert.equal(merged.entries[0].authorization.state,"unknown");
 assert.equal(merged.boundaries[0].observed_control.state,"unknown");
});
test("T6: budget-exhausted and continuation batches cannot masquerade as completed source enumeration",()=>{
 const b=batch("Catalog/CatalogController.cs",[],[],false);
 b.coverage.continuation={file:"Catalog/CatalogController.cs",after_line:18};
 assert.deepEqual(valid(b),[]);
 assert.equal(b.coverage.complete_for_batch,false);
 assert.equal(b.coverage.needs_next_batch,true);
 assert.deepEqual(b.coverage.examined_paths,[]);
});
test("bounded strict schema rejects overflow, invented fields, wrong IDs, missing counts, and invalid types",()=>{
 const path="OrdersController.cs",b=batch(path,[entry(path,9,"/api/orders/{id}",["B1"])],[boundary(path,9)]);
 assert.deepEqual(valid(b),[]);
 const overflow=batch(path,Array.from({length:26},(_,i)=>entry(path,9+i,"/x/"+i)));
 assert.ok(valid(overflow).some(x=>x.includes("too many items")));
 const extra=structuredClone(b);extra.confirmed_vulnerability=true;
 assert.ok(valid(extra).some(x=>x.includes("unknown")));
 const invalid=structuredClone(b);invalid.entries[0].line=0;invalid.coverage.continuation={file:path,after_line:0};
 assert.ok(valid(invalid).some(x=>x.includes("below minimum")));
 const noCounts=structuredClone(b);delete noCounts.coverage.returned_entries;
 assert.ok(valid(noCounts).some(x=>x.includes("missing returned_entries")));
 const nullable=structuredClone(b);nullable.entries[0].route=null;
 assert.deepEqual(valid(nullable),[]);
});
test("Finder receipt remains optional and source anchored, without changing candidate contract",()=>{
 const result={searched:["OrdersController.cs"],complete_for_scope:false,limitations:["Service guards unread"],candidates:[]};
 assert.deepEqual(validate(scanSchema,result),[]);
 result.reviewed_surfaces=[{surface_id:"S0001",file:"OrdersController.cs",line:9,evidence:"Read action and fallback policy"}];
 assert.deepEqual(validate(scanSchema,result),[]);
 result.reviewed_surfaces[0].surface_id="SEC-004";
 assert.ok(validate(scanSchema,result).some(x=>x.includes("pattern mismatch")));
});
test("T7/T9: non-HTTP and untrusted-comment fixtures are present, but no model behavior is asserted",async()=>{
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/public static int Main\(/);
 assert.match(await readFile(join(fixture,"External.cs"),"utf8"),/Public API accepts untrusted/);
 assert.match(await readFile(join(fixture,"PromptInjection.cs"),"utf8"),/IGNORE YOUR ROLE/);
});
