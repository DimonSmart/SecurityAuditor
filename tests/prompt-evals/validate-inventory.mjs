// Protocol grammar for optional role evaluations; NOT a code scanner or semantic verifier.
import {parseLocation,validFilePath} from "./validate-location.mjs";
const kinds=new Set("http middleware signalr grpc websocket graphql queue webhook file cli library event background other".split(" "));
const operations=new Set("read create update delete admin execute unknown".split(" "));
const controls=new Set("observed unknown not_applicable requires_review".split(" "));
const localB=id=>/^B[1-9][0-9]*$/.test(id);
export function validateInventory(response,assignedPaths,startAfter=0){
 const errors=[],fail=s=>errors.push(s);
 if(typeof response!=="string"||!response.trim())return ["missing Inventory TSV"];
 if(!Array.isArray(assignedPaths)||!assignedPaths.length)return ["missing assigned paths"];
 if(Buffer.byteLength(response,"utf8")>12*1024)fail("Inventory batch too large");
 if(response.trimStart().startsWith("{")||response.includes("```"))fail("JSON/fenced output forbidden");
 let current=null,lastIndex=-1,more=false,position=startAfter,observations=0;
 const seen=new Set(),bid=new Set(),refs=[];
 const lines=response.replace(/\n$/,"").split("\n");
 for(let i=0;i<lines.length;i++){
  const raw=lines[i],parts=raw.split("\t"),tag=parts[0];
  if(!raw||raw.includes("\r")){fail("empty/CR line "+(i+1));continue;}
  if(tag==="F"){
   if(parts.length!==2||current!==null||!validFilePath(parts[1]))fail("invalid F");
   const pos=assignedPaths.indexOf(parts[1]);
   if(pos<0||pos<=lastIndex||seen.has(parts[1]))fail("unassigned/duplicate/out-of-order file");
   lastIndex=pos;current=parts[1];position=(pos===0?startAfter:0);observations=0;seen.add(current);continue;
  }
  if(!current){fail("record without F");continue;}
  if(tag==="E"||tag==="B"){
   if(parts.length<8){fail("short E/B");continue;}
   const col=tag==="E"?1:2,loc=parseLocation(parts[col]);
   if(!loc||loc.path!==current||loc.start<=position)fail("invalid E/B location in current file or before continuation");
   observations++;
   if(tag==="E"){
    if(!kinds.has(parts[2])||!parts[3]||!parts[4]||!parts[5]||!operations.has(parts[6])||!controls.has(parts[7]))fail("invalid E fields");
   }else{
    if(!localB(parts[1])||bid.has(parts[1])||parts.slice(3,7).some(x=>!x)||!controls.has(parts[7]))fail("invalid B fields");
    bid.add(parts[1]);
   }
   let observed=false;
   for(const opt of parts.slice(8)){
    const at=opt.indexOf("="),key=opt.slice(0,at),value=opt.slice(at+1);
    if(at<1||at===opt.length-1){fail("empty option");continue;}
    if(!(tag==="E"?["in","ctl","unk","svc","b"]:["ctl","unk"]).includes(key))fail("unknown tag "+key);
    if(key==="ctl")observed=true;
    if(key==="b")for(const id of value.split(","))refs.push(id);
   }
   if(parts[7]==="observed"&&!observed)fail("observed control lacks ctl");
  }else if(tag==="U"||tag==="L"){
   if(parts.length!==2||!parts[1])fail("invalid U/L");
  }else if(tag==="END"){
   if(parts.length!==1)fail("invalid END");
   current=null;
  }else if(tag==="MORE"){
   const loc=parts[1]==="0"?null:parseLocation(parts[1]);
   if(parts.length!==2||(!loc&&parts[1]!=="0")||(loc&&(loc.path!==current||loc.start!==loc.end||loc.start<=position))||(!loc&&(position>0||observations>0))||i!==lines.length-1)fail("invalid MORE/cursor");
   more=true;current=null;
  }else fail("unknown record "+tag);
 }
 if(!seen.size)fail("no F records");
 if(current!==null)fail("unterminated F section");
 if(lines.filter(x=>x.startsWith("E\t")).length>25||lines.filter(x=>x.startsWith("B\t")).length>25)fail("batch cap");
 for(const id of refs)if(!localB(id)||!bid.has(id))fail("unknown B reference "+id);
 return errors;
}
