// Optional prompt-eval/fixture validator. Not a security scanner or agent runtime.
const pathOk=p=>!!p&&!p.startsWith("/")&&!/^[a-z]:/i.test(p)&&p.split("/").every(x=>x&&x!=="."&&x!=="..");
const secId=/^SEC-0(?:0[1-9]|[1-6][0-9]|7[0-4])$/;
const surfaceId=/^S[0-9]{4,}$/;
export function validateFinder(response){
 const errors=[];const fail=m=>errors.push(m);
 if(typeof response!=="string"||!response.trim())return ["empty Finder response"];
 if(response.trimStart().startsWith("{")||response.includes("```"))fail("JSON/Markdown forbidden");
 const lines=response.replace(/\n$/,"").split("\n");
 let findings=0,reviews=0,none=0,done=false,limits=0;
 const seen=new Set();
 for(let i=0;i<lines.length;){
  const tag=lines[i];
  if(!tag||tag.includes("\r")){fail("blank/CR line");i++;continue;}
  if(tag.startsWith("FINDING ")||tag.startsWith("REVIEW ")){
   const finding=tag.startsWith("FINDING "), id=tag.slice(finding?8:7);
   if(!(finding?secId:surfaceId).test(id))fail("invalid block ID: "+id);
   if(i+3>=lines.length){fail("incomplete "+tag);break;}
   const part=lines.slice(i+1,i+4),prefix=["FILE ","WHY ","CODE "];
   for(let j=0;j<3;j++)if(!part[j].startsWith(prefix[j])||!part[j].slice(prefix[j].length).trim())fail("missing "+prefix[j]);
   const path=part[0].slice(5),quote=part[2].slice(5);
   if(!pathOk(path))fail("bad file path");
   if(!quote.trim()||quote.includes("\t")||/^\d+$/.test(quote)||quote.startsWith("> ")||quote.includes("..."))fail("invalid source quote");
   const key=tag+"|"+path+"|"+quote;if(seen.has(key))fail("duplicate evidence");seen.add(key);
   if(finding)findings++;else reviews++;i+=4;continue;
  }
  if(tag==="NO_FINDINGS"){none++;i++;continue;}
  if(tag.startsWith("LIMIT ")){if(!tag.slice(6).trim())fail("empty LIMIT");limits++;i++;continue;}
  if(tag==="DONE"){if(i!==lines.length-1)fail("DONE must be last");done=true;i++;continue;}
  if(tag.startsWith("BLOCKED: ")&&lines.length===1)return [];
  fail("unexpected line "+(i+1)+": "+tag);i++;
 }
 if(findings>12)fail("finding cap");
 if(reviews>25)fail("review cap");
 if(none>1||(none&&findings))fail("NO_FINDINGS incompatible with FINDING");
 if(!findings&&!reviews&&!limits&&!none)fail("no result");
 if(done&&limits)fail("DONE incompatible with LIMIT");
 return errors;
}
