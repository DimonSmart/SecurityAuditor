import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {parseLocation,validFilePath} from "./prompt-evals/validate-location.mjs";
import {validateFinder} from "./prompt-evals/validate-finder.mjs";
import {validateInventory} from "./prompt-evals/validate-inventory.mjs";

test("universal references support one line, inclusive range and optional comment",()=>{
 assert.deepEqual(parseLocation("src/App.cs:42"),{path:"src/App.cs",start:42,end:42,comment:null});
 assert.deepEqual(parseLocation("src/App.cs:42-58 | inspected method"),{path:"src/App.cs",start:42,end:58,comment:"inspected method"});
 for(const bad of ["../App.cs:3","/abs/App.cs:3","C:/App.cs:3","src\\App.cs:3",
  "src/App.cs:0","src/App.cs:-4","src/App.cs:4-2","src/App.cs:4-0",
  "src/App.cs:4 | ","src/App.cs:NaN","src/App.cs:4-999999999999999999999999"]){
  assert.equal(parseLocation(bad),null,bad);
 }
 assert.equal(validFilePath("src/My.File.cs"),true);
});
test("source range may be validated against actual file line bounds",async()=>{
 const path="tests/fixtures/inventory-app/OrdersController.cs";
 const lines=(await readFile(path,"utf8")).split("\n");
 const line=lines.findIndex(x=>x.includes("Get(int orderId)"))+1;
 assert.ok(line>0);
 const ref=parseLocation(path+":"+line);
 assert.equal(ref.start,line);
 assert.ok(ref.end<=lines.length);
 const impossible=parseLocation(path+":"+(lines.length+100));
 assert.ok(impossible.end>lines.length);
 // Grammar alone cannot prove that a range exists; Root must read the file.
});
test("same source line need not have a unique textual quote",()=>{
 const content="return value;\nreturn value;";
 assert.equal(content.split("\n").length,2);
 assert.deepEqual(parseLocation("A.cs:1"),{path:"A.cs",start:1,end:1,comment:null});
 assert.deepEqual(parseLocation("A.cs:2"),{path:"A.cs",start:2,end:2,comment:null});
});
test("Finder accepts numbered source refs without reproducing code",()=>{
 assert.deepEqual(validateFinder("FINDING SEC-031\nsrc/App.cs:7-9 | Input reaches path sink"),[]);
 assert.ok(validateFinder("FINDING SEC-031\nsrc/App.cs:7-9").length,"missing FINDING hypothesis must fail");
 assert.ok(validateFinder("FINDING SEC-031\nsrc/App.cs:7-9 | ").length,"empty FINDING hypothesis must fail");
 assert.deepEqual(validateFinder("REVIEW S0001\nsrc/App.cs:7-9 | Inspected endpoint input flow"),[]);
 assert.deepEqual(validateFinder("NO_FINDINGS\nDONE"),[]);
 assert.ok(validateFinder("FINDING SEC-031\nFILE src/App.cs\nCODE something").length);
});
test("Inventory v4 E/B/MORE use the shared path:line[-endLine] format",()=>{
 const f="OrdersController.cs";
 const record=["F\t"+f,
   "E\t"+f+":8\thttp\tGET /orders/{id} | Get | read\tunknown | service owner guard unseen",
   "B\t"+f+":9\tobject_access\tuser -> order | owner check\tunknown | service not inspected\tFOR="+f+":8",
   "MORE\t"+f+":9"].join("\n");
 assert.deepEqual(validateInventory(record,[f]),[]);
 assert.ok(validateInventory(record.replace("MORE\t"+f+":9","MORE\t"+f+":4"),[f],5).length);
 assert.ok(validateInventory(["F\t"+f,"E\t"+f+":8\thttp\tGET /orders | Get | read\tunknown | guard unseen","MORE\t0"].join("\n"),[f]).length);
});
test("Map, Investigator and Verifier share numbered source locations without JSON",async()=>{
 const names=["threat-model","investigation","verification"];
 for(const name of names){
  const protocol=await readFile("schemas/"+name+".lines.md","utf8");
  assert.match(protocol,/line\[-endLine\]/);
  assert.doesNotMatch(protocol,/schema\.json/);
 }
});
