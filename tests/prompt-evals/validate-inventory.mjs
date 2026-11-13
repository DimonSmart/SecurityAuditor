// Grammar-only Inventory checks for tests and optional LLM evaluation.
// Security reasoning, source authenticity, E/B linkage semantics and coverage are Root responsibilities.
import {parseLocation,validFilePath} from "./validate-location.mjs";

const entryKinds=new Set("http middleware signalr grpc websocket graphql queue webhook file cli library event background other".split(" "));
const statuses=new Set(["observed","unknown","not_applicable","requires_review"]);
const boundaryKind=/^[a-z][a-z0-9_]*$/;

function parseControl(raw){
 const m=/^(observed|unknown|not_applicable|requires_review) \| (.+)$/.exec(raw||"");
 return m&&statuses.has(m[1])&&m[2].trim()?{status:m[1],detail:m[2]}:null;
}
function parseBoundary(raw){
 const m=/^(.+?) -> (.+?) \| (.+)$/.exec(raw||"");
 return m&&m[1].trim()&&m[2].trim()&&m[3].trim()?{source:m[1],target:m[2],expected:m[3]}:null;
}
export {parseControl,parseBoundary};

export function validateInventory(response,assignedPaths,startAfter=0){
 const errors=[],bad=message=>errors.push(message);
 if(typeof response!=="string"||!response.trim())return ["missing Inventory response"];
 if(/^BLOCKED: \S[^\r\n]*$/.test(response.trim()))return [];
 if(!Array.isArray(assignedPaths)||!assignedPaths.length||assignedPaths.length>25||
    new Set(assignedPaths).size!==assignedPaths.length||assignedPaths.some(p=>!validFilePath(p)))return ["invalid assigned paths"];
 if(!Number.isSafeInteger(startAfter)||startAfter<0)return ["invalid continuation cursor"];
 if(Buffer.byteLength(response,"utf8")>12*1024)bad("Inventory batch too large");
 if(response.trimStart().startsWith("{")||response.includes("```"))bad("no JSON/fences");
 const lines=response.replace(/\n$/,"").split("\n");
 let current=null,lastIndex=-1,lastLocation=0,lastEnd=0,position=0,hasL=false,observations=0,foundMore=false,ecount=0,bcount=0;
 const seenFiles=new Set(),seenObs=new Set(),entries=new Set(),links=[];
 for(let i=0;i<lines.length;i++){
  const row=lines[i];
  if(!row||row.includes("\r")){bad("blank/CR line");continue;}
  const c=row.split("\t"),tag=c[0];
  if(tag==="F"){
   if(c.length!==2||current!==null||!validFilePath(c[1]))bad("bad F");
   const n=assignedPaths.indexOf(c[1]);
   if(n<0||n<=lastIndex||seenFiles.has(c[1]))bad("unassigned, repeated or unordered F");
   lastIndex=n;seenFiles.add(c[1]);current=c[1];position=n===0?startAfter:0;lastLocation=position;lastEnd=position;hasL=false;observations=0;
   continue;
  }
  if(!current){bad("record outside F");continue;}
  if(tag==="E"||tag==="B"){
   const isE=tag==="E";
   if(c.length!==(isE?5:5)&&!(tag==="B"&&c.length===6)){bad("wrong E/B field count");continue;}
   const loc=parseLocation(c[1]);
   if(!loc||loc.path!==current||loc.start<=position||loc.start<lastLocation){bad("invalid/out-of-order E/B location");continue;}
   lastLocation=loc.start;lastEnd=Math.max(lastEnd,loc.end);observations++;
   if(isE){
    if(!entryKinds.has(c[2])||!c[3].trim()||!parseControl(c[4]))bad("invalid E contents");
    entries.add(c[1].split(" | ")[0]);ecount++;
   }else{
    if(!boundaryKind.test(c[2])||!parseBoundary(c[3])||!parseControl(c[4]))bad("invalid B contents");
    if(c.length===6){
      if(!c[5].startsWith("FOR=")||!parseLocation(c[5].slice(4))||
          c[5].slice(4).includes(" | "))bad("invalid FOR");
      else links.push(c[5].slice(4));
    }
    bcount++;
   }
   const key=tag+"\t"+c[1]+"\t"+c[2]+"\t"+c[3];
   if(seenObs.has(key))bad("duplicate E/B observation");
   seenObs.add(key);
  }else if(tag==="U"||tag==="L"){
   if(c.length!==2||!c[1].trim())bad("invalid U/L");
   if(tag==="L")hasL=true;
  }else if(tag==="END"){
   if(c.length!==1||hasL)bad("END after incomplete L or with fields");
   current=null;
  }else if(tag==="MORE"){
   const ref=c[1]==="0"?null:parseLocation(c[1]);
   if(c.length!==2||i!==lines.length-1||foundMore||
      (ref?(ref.path!==current||ref.start!==ref.end||ref.comment!==null||
        ref.start<=position||ref.start<lastEnd):(c[1]!=="0"||position>0||observations>0)))bad("invalid MORE cursor");
   foundMore=true;current=null;
  }else bad("unknown record "+tag);
 }
 if(!seenFiles.size)bad("no file section");
 if(current!==null)bad("missing END/MORE");
 if(ecount>25||bcount>25)bad("record count exceeded");
 for(const link of links)if(!entries.has(link))bad("FOR does not match an emitted E location");
 return errors;
}
