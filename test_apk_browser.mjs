import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {pathToFileURL} from "node:url";
import {spawn} from "node:child_process";
import assert from "node:assert/strict";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,timeout=20000){const t=Date.now();while(Date.now()-t<timeout){try{const x=await fn();if(x)return x}catch{}await sleep(100)}throw Error("Readiness timeout")}
const profile=await fs.mkdtemp(path.join(os.tmpdir(),"midas-browser-audit-"));
const chrome=spawn(process.env.CHROME_BIN||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",["--headless","--disable-gpu","--disable-background-networking","--no-first-run","--no-default-browser-check","--remote-debugging-port=0","--user-data-dir="+profile,"about:blank"],{stdio:"ignore"});
let ws;
try{
 const portInfo=await until(async()=>await fs.readFile(path.join(profile,"DevToolsActivePort"),"utf8"));
 const dbg=Number(portInfo.split("\n")[0]);
 const page=await until(async()=>{const l=await (await fetch("http://127.0.0.1:"+dbg+"/json/list")).json();return l.find(x=>x.type==="page"&&x.webSocketDebuggerUrl)});
 ws=new WebSocket(page.webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{ws.addEventListener("open",resolve,{once:true});ws.addEventListener("error",reject,{once:true})});
 let seq=0;const pending=new Map(),network=[];
 ws.addEventListener("message",e=>{const m=JSON.parse(e.data);if(m.id&&pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(m.error.message)):p.resolve(m.result)}else if(m.method==="Network.requestWillBeSent"&&/^https?:/.test(m.params.request.url))network.push(m.params.request.url)});
 const cdp=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}))});
 const js=async(expression)=>{const r=await cdp("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error("Page JS failed: "+JSON.stringify(r.exceptionDetails));return r.result.value};
 await cdp("Page.enable");await cdp("Network.enable");await cdp("DOM.enable");
 const results=[];
 await fs.mkdir("browser-audit",{recursive:true});
 async function screenshot(label){const p=await cdp("Page.captureScreenshot",{format:"png",fromSurface:true,captureBeyondViewport:false});await fs.writeFile(path.join("browser-audit",label+".png"),Buffer.from(p.data,"base64"))}

 const apk=process.argv[2];if(!apk)throw Error("Pass the reviewed APK path");
 const expected=163780304;assert.equal((await fs.stat(apk)).size,expected);
 const short=path.join(profile,"wrong-size.apk"),wrong=path.join(profile,"same-size-synthetic-zero.apk");
 await fs.writeFile(short,"not an APK");
 await fs.writeFile(wrong,"");await fs.truncate(wrong,expected);
 for(const [label,width,height,mobile] of [["desktop",1280,1000,false],["mobile",390,844,true]]){
  await cdp("Emulation.setDeviceMetricsOverride",{width,height,deviceScaleFactor:1,mobile,screenWidth:width,screenHeight:height});
  await cdp("Page.navigate",{url:pathToFileURL(path.resolve("reviewer/apk-preflight.html")).href});
  await until(async()=>await js('document.getElementById("result")?.dataset.state==="idle"'));
  assert.equal(await js('document.getElementById("verify").disabled'),true);
  assert.equal(await js('document.documentElement.scrollWidth<=document.documentElement.clientWidth+1'),true);
  const tests=[];
  for(const [name,file,state,marker] of [["wrong_size",short,"fail","wrong size"],["exact_review_apk",apk,"pass","exact file size and SHA-256 match"],["same_size_wrong_hash",wrong,"fail","SHA-256 does not match"]]){
   const doc=await cdp("DOM.getDocument");
   const node=await cdp("DOM.querySelector",{nodeId:doc.root.nodeId,selector:"#apk"});
   await cdp("DOM.setFileInputFiles",{nodeId:node.nodeId,files:[path.resolve(file)]});
   assert.equal(await js('document.getElementById("result").dataset.state'),"idle");
   assert.equal(await js('document.getElementById("verify").disabled'),false);
   await js('document.getElementById("verify").click();true');
   await until(async()=>await js('["pass","fail","error"].includes(document.getElementById("result").dataset.state)'),45000);
   const r=await js('({state:document.getElementById("result").dataset.state,text:document.getElementById("result").textContent,disabled:document.getElementById("verify").disabled})');
   assert.equal(r.state,state);assert.ok(r.text.includes(marker));assert.equal(r.disabled,false);
   if(name==="exact_review_apk"){assert.ok(r.text.includes("9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260"));await screenshot("pocket-"+label)}
   tests.push({name,expected_state:state,observed_state:r.state,passed:true});
  }
  await js('document.getElementById("reset").click();true');
  assert.equal(await js('document.getElementById("apk").files.length'),0);
  assert.equal(await js('document.getElementById("result").dataset.state'),"idle");
  assert.equal(await js('document.getElementById("verify").disabled'),true);
  results.push({label,viewport:[width,height],no_horizontal_overflow:true,tests,selection_reset_passed:true});
  console.log(label,JSON.stringify(tests));
 }
 assert.deepEqual(network,[]);
 await fs.writeFile("APK_BROWSER_AUDIT.json",JSON.stringify({browser:"isolated Chrome headless",apk_bytes:expected,apk_sha256:"9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260",results,external_http_requests:network.length,scope:"Local integrity only, no Android install, wallet or runtime test"},null,2)+"\n");

 assert.deepEqual(network,[],"Page made an external HTTP request");
 console.log("Browser verification passed; external HTTP requests: "+network.length);
}finally{
 if(ws)ws.close();chrome.kill("SIGTERM");await sleep(500);
 await fs.rm(profile,{recursive:true,force:true}).catch(()=>{});
}
