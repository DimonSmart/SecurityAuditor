import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validateFinder} from "./prompt-evals/validate-finder.mjs";
import {validateInventory} from "./prompt-evals/validate-inventory.mjs";

const resolveQuote=(content,quote)=>{
 const matches=content.split("\n").map((line,i)=>line.includes(quote)?i+1:null).filter(Boolean);
 return matches.length===1?matches[0]:null;
};
test("quote resolution distinguishes unique, absent and ambiguous anchors",()=>{
 const src=["const value = 3;","return value;","return value;"].join("\n");
 assert.equal(resolveQuote(src,"const value = 3;"),1);
 assert.equal(resolveQuote(src,"return value;"),null);
 assert.equal(resolveQuote(src,"nonexistent"),null);
});
test("Finder accepts compact source quote and rejects invented line-number fields",async()=>{
 const file="tests/fixtures/inventory-app/OrdersController.cs";
 const src=await readFile(file,"utf8");
 const line=src.split("\n").find(x=>x.includes("Get("));
 assert.ok(line);
 const quote=line.trim();
 const result=["FINDING SEC-004","FILE "+file,"WHY Object ownership check requires investigation","CODE "+quote,"LIMIT OrderService not inspected"].join("\n");
 assert.deepEqual(validateFinder(result),[]);
 assert.ok(resolveQuote(src,quote));
 assert.ok(validateFinder(result.replace("CODE "+quote,"CODE 15")).length);
});
test("Inventory accepts quoted E/B source anchors and MORE cursor",()=>{
 const q="public IActionResult Get(int id)";
 const record=["F\tOrdersController.cs","E\t"+q+"\thttp\tGet\t/orders/{id}\tGET\tread\tunknown","B\tB1\t"+q+"\tobject_access\tuser\torder\towner check\tunknown","MORE\t"+q].join("\n");
 assert.deepEqual(validateInventory(record,["OrdersController.cs"]),[]);
 assert.ok(validateInventory(record.replace("MORE\t"+q,"MORE\t999"),["OrdersController.cs"]).length);
});
test("other agent schemas require quote instead of source line",async()=>{
 for(const name of ["threat-model","investigation","verification"]){
  const data=JSON.parse(await readFile("schemas/"+name+".schema.json","utf8"));
  const item=name==="threat-model"?data.properties.priorities.items:data.properties.evidence.items;
  assert.ok(item.required.includes("quote"),name);
  assert.ok(!item.required.includes("line"),name);
  assert.ok(!("line" in item.properties),name);
 }
});
