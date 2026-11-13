// Wire-format only: no source scanner, LLM imitation, or runtime dispatcher.
import {parseLocation} from "./validate-location.mjs";
const sec=/^SEC-0(?:0[1-9]|[1-6][0-9]|7[0-4])$/;
const surface=/^S[0-9]{4,}$/;
export function validateFinder(response){
 const errors=[],fail=s=>errors.push(s);
 if(typeof response!=="string"||!response.trim())return ["empty Finder result"];
 if(response.trimStart().startsWith("{")||response.includes("```"))fail("JSON/Markdown forbidden");
 const lines=response.replace(/\n$/,"").split("\n");
 let findings=0,reviews=0,limits=0,none=0,done=false;
 const seen=new Set();
 for(let i=0;i<lines.length;){
  const row=lines[i];
  if(!row||row.includes("\r")){fail("empty/CR line");i++;continue;}
  if(row.startsWith("FINDING ")||row.startsWith("REVIEW ")){
   const finding=row.startsWith("FINDING "),id=row.slice(finding?8:7);
   if(!(finding?sec:surface).test(id))fail("invalid record ID");
   if(i+1>=lines.length){fail("missing location");break;}
   const pos=parseLocation(lines[i+1]);
   if(!pos)fail("invalid source location");
   if(finding&&pos&&!pos.comment)fail("FINDING needs a concrete suspicion comment");
   if(!finding&&pos&&!pos.comment)fail("REVIEW needs actual review description");
   const key=row+"|"+lines[i+1].split(" | ")[0];
   if(seen.has(key))fail("duplicate record");seen.add(key);
   if(finding)findings++;else reviews++;
   i+=2;continue;
  }
  if(row==="NO_FINDINGS"){none++;i++;continue;}
  if(row.startsWith("LIMIT ")){if(!row.slice(6).trim())fail("empty LIMIT");limits++;i++;continue;}
  if(row==="DONE"){if(i!==lines.length-1)fail("DONE must be final");done=true;i++;continue;}
  if(row.startsWith("BLOCKED: ")&&lines.length===1)return [];
  fail("unexpected line "+(i+1)+": "+row);i++;
 }
 if(findings>12)fail("finding cap");
 if(reviews>25)fail("review cap");
 if(none>1||(none&&findings))fail("NO_FINDINGS conflicts with findings");
 if(!findings&&!reviews&&!limits&&!none)fail("no result");
 if(done&&limits)fail("DONE conflicts with unfinished work");
 return errors;
}
