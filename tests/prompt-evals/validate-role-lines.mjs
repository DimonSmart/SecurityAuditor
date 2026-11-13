// Test and optional prompt-eval wire-format checks, never a replacement for LLM security reasoning.
import {parseLocation,validFilePath} from "./validate-location.mjs";

const categories=new Set("authentication injection xss files network configuration mobile ai privacy resilience".split(" "));
const investigationStatuses=new Set(["suspected","not_issue","needs_context"]);
const verificationStatuses=new Set(["confirmed","false_positive","needs_verification"]);
const severities=new Set(["critical","high","medium","low"]);

function prep(reply){
 if(typeof reply!=="string"||!reply.trim())return {errors:["empty agent reply"],lines:[]};
 if(reply.trimStart().startsWith("{")||reply.includes("```"))return {errors:["JSON/fences not allowed"],lines:[]};
 const lines=reply.replace(/\n$/,"").split("\n");
 if(lines.length===1&&/^BLOCKED: \S/.test(lines[0]))return {errors:[],lines,blocked:true};
 return {errors:[],lines};
}
const fail=(errs,message)=>{errs.push(message);};
const location=(txt,comment=false)=>{
 const ref=parseLocation(txt);
 return !!ref&&(!comment||!!ref.comment);
};

export function validateMap(reply){
 const {errors,lines,blocked}=prep(reply);if(blocked||errors.length)return errors;
 let count=0,limits=0,empty=0;const seen=new Set();
 for(let i=0;i<lines.length;){
  const row=lines[i];
  if(row.startsWith("P ")){
   const category=row.slice(2);
   if(!categories.has(category))fail(errors,"unknown Finder category");
   if(i+1>=lines.length){fail(errors,"missing priority location");break;}
   const source=lines[i+1];
   if(!location(source,true))fail(errors,"invalid priority location or missing why");
   if(seen.has(category+"|"+source))fail(errors,"duplicate priority");
   seen.add(category+"|"+source);count++;i+=2;continue;
  }
  if(row==="NO_PRIORITIES"){empty++;i++;continue;}
  if(row.startsWith("LIMIT ")){if(!row.slice(6).trim())fail(errors,"empty LIMIT");limits++;i++;continue;}
  fail(errors,"unknown Map record at "+(i+1));i++;
 }
 if(count>6)fail(errors,"too many priorities");
 if(limits>6)fail(errors,"too many limitations");
 if(empty>1||(empty&&count))fail(errors,"NO_PRIORITIES conflicts with P");
 if(!count&&!empty)fail(errors,"Map needs P or NO_PRIORITIES");
 return errors;
}

export function validateInvestigator(reply){
 const {errors,lines,blocked}=prep(reply);if(blocked||errors.length)return errors;
 const status=lines[0]?.startsWith("STATUS ")?lines[0].slice(7):null;
 if(!investigationStatuses.has(status))fail(errors,"invalid Investigator STATUS");
 if(!lines[1]?.startsWith("WHY ")||!lines[1].slice(4).trim())fail(errors,"missing WHY");
 let count=0,need=0,inNeed=false;const seen=new Set();
 for(const row of lines.slice(2)){
  if(row.startsWith("NEED ")){
   inNeed=true;const path=row.slice(5);
   if(!validFilePath(path))fail(errors,"invalid NEED path");
   if(seen.has("need:"+path))fail(errors,"duplicate NEED path");
   seen.add("need:"+path);need++;continue;
  }
  if(inNeed)fail(errors,"locations must precede NEED");
  const ref=parseLocation(row);
  if(!ref)fail(errors,"invalid evidence location");
  if(seen.has("src:"+row))fail(errors,"duplicate evidence");
  seen.add("src:"+row);count++;
 }
 if(count>12)fail(errors,"too many evidence locations");
 if(need>8)fail(errors,"too many NEED paths");
 if((status==="suspected"||status==="not_issue")&&!count)fail(errors,"source evidence required for decisive Investigator status");
 return errors;
}

export function validateVerifier(reply){
 const {errors,lines,blocked}=prep(reply);if(blocked||errors.length)return errors;
 const status=lines[0]?.startsWith("STATUS ")?lines[0].slice(7):null;
 if(!verificationStatuses.has(status))fail(errors,"invalid Verifier STATUS");
 let i=1;
 if(status==="confirmed"){
  if(!lines[i]?.startsWith("SEVERITY ")||!severities.has(lines[i].slice(9)))fail(errors,"confirmed requires explicit severity");
  i++;
 }else if(lines[i]?.startsWith("SEVERITY "))fail(errors,"unconfirmed results must omit SEVERITY");
 if(!lines[i]?.startsWith("WHY ")||!lines[i].slice(4).trim())fail(errors,"missing WHY");
 i++;let count=0;const seen=new Set();
 for(;i<lines.length;i++){
  if(!location(lines[i]))fail(errors,"invalid evidence location");
  if(seen.has(lines[i]))fail(errors,"duplicate evidence");
  seen.add(lines[i]);count++;
 }
 if(count>12)fail(errors,"too many evidence locations");
 if(["confirmed","false_positive"].includes(status)&&!count)fail(errors,"source evidence required for decisive Verifier status");
 return errors;
}
