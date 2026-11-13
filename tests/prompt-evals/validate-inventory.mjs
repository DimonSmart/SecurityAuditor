// Wire-format validation for optional LLM prompt evaluations only.
// This is not a code scanner, a semantic verifier or a replacement for native Codex agents.
const kinds=new Set("http middleware signalr grpc websocket graphql queue webhook file cli library event background other".split(" "));
const operations=new Set("read create update delete admin execute unknown".split(" "));
const controls=new Set("observed unknown not_applicable requires_review".split(" "));
const goodPath=p=>p && !p.startsWith("/") && !/^[A-Za-z]:/.test(p) && !p.split("/").some(x=>!x||x==="."||x==="..");
const validQuote=q=>q&&q.trim().length>=5&&!/^\d+$/.test(q)&&!q.includes("...")&&!q.startsWith("> ");
const localB=n=>/^B[1-9][0-9]*$/.test(n);
export function validateInventory(response,assignedPaths){
 const errors=[];
 const fail=s=>errors.push(s);
 if(typeof response!=="string" || !response.trim())return ["missing raw TSV"];
 if(!Array.isArray(assignedPaths)||!assignedPaths.length)return ["missing assigned paths"];
 if(Buffer.byteLength(response,"utf8")>12*1024)fail("Inventory batch too large");
 if(response.trimStart().startsWith("{")||response.includes("```"))fail("JSON/fenced output is forbidden");
 let current=null,lastIndex=-1,more=false;
 const seen=new Set(),bid=new Set(),refs=[];
 const lines=response.replace(/\n$/,"").split("\n");
 for(let i=0;i<lines.length;i++){
  const raw=lines[i],parts=raw.split("\t"),tag=parts[0];
  if(!raw||raw.includes("\r")){fail("empty/CR line "+(i+1));continue;}
  if(tag==="F"){
   if(parts.length!==2||current!==null||!goodPath(parts[1]))fail("invalid F "+(i+1));
   const pos=assignedPaths.indexOf(parts[1]);
   if(pos<0||pos<=lastIndex||seen.has(parts[1]))fail("unassigned/duplicate/order file "+parts[1]);
   lastIndex=pos;current=parts[1];seen.add(current);continue;
  }
  if(!current){fail("record without active F at "+(i+1));continue;}
  if(tag==="E" || tag==="B"){
   if(parts.length<8){fail("incomplete "+tag+" at "+(i+1));continue;}
   if(tag==="E"){
    if(!validQuote(parts[1])||!kinds.has(parts[2])||!parts[3]||!parts[4]||!parts[5]||!operations.has(parts[6])||!controls.has(parts[7]))fail("invalid E fields "+(i+1));
   }else{
    if(!localB(parts[1])||bid.has(parts[1])||!validQuote(parts[2])||parts.slice(3,7).some(x=>!x)||!controls.has(parts[7]))fail("invalid B fields "+(i+1));
    bid.add(parts[1]);
   }
   let observed=false;
   for(const opt of parts.slice(8)){
    const split=opt.indexOf("=");
    if(split<=0||split===opt.length-1){fail("invalid option "+(i+1));continue;}
    const key=opt.slice(0,split),value=opt.slice(split+1);
    if(!(tag==="E"?["in","ctl","unk","svc","b"]:["ctl","unk"]).includes(key))fail("unknown option "+key);
    if(key==="ctl")observed=true;
    if(key==="b")for(const b of value.split(","))refs.push(b);
   }
   if(parts[7]==="observed"&&!observed)fail("observed control without ctl at "+(i+1));
  }else if(tag==="U" || tag==="L"){
   if(parts.length!==2||!parts[1])fail("invalid "+tag+" at "+(i+1));
  }else if(tag==="END"){
   if(parts.length!==1)fail("invalid END");
   current=null;
  }else if(tag==="MORE"){
   if(parts.length!==2 || !(parts[1]==="0"||validQuote(parts[1])) || i!==lines.length-1)fail("invalid MORE");
   more=true;current=null;
  }else fail("unknown record "+tag);
 }
 if(!seen.size)fail("no F records");
 if(current!==null)fail("unterminated F block");
 if(lines.filter(x=>x.startsWith("E\t")).length>25||lines.filter(x=>x.startsWith("B\t")).length>25)fail("batch record cap");
 for(const b of refs)if(!localB(b)||!bid.has(b))fail("unknown local B ref "+b);
 return errors;
}
