// Test/evaluation grammar only; semantic source checks belong to Root, not a scripted scanner.
export function parseLocation(text){
 if(typeof text!=="string"||!text||text.includes("\n")||text.includes("\r")||text.includes("\t"))return null;
 const match=/^(.+):([1-9][0-9]*)(?:-([1-9][0-9]*))?(?: \| (.+))?$/.exec(text);
 if(!match)return null;
 const [,path,a,b,comment]=match;
 if(!path||path.includes(":")||path.includes("\\")||path.startsWith("/")||path.startsWith("./")||/^[A-Za-z]:/.test(path)||path.split("/").some(x=>!x||x==="."||x===".."))return null;
 const start=Number(a),end=b===undefined?start:Number(b);
 if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||end<start)return null;
 if(comment!==undefined&&!comment.trim())return null;
 return {path,start,end,comment:comment??null};
}
export function validFilePath(path){
 return !!path&&!path.includes(":")&&!path.includes("\\")&&!path.startsWith("/")&&!/^[A-Za-z]:/.test(path)&&path.split("/").every(x=>x&&x!=="."&&x!=="..");
}
