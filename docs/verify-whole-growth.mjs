import fs from 'node:fs/promises';
let [http,cdp,dir]=process.argv.slice(2);
const target=(await (await fetch(cdp+'/json/list')).json()).find(x=>x.type==='page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((ok,fail)=>{ws.addEventListener('open',ok,{once:true});ws.addEventListener('error',fail,{once:true})});
let id=0;const pending=new Map;
ws.addEventListener('message',e=>{let m=JSON.parse(e.data);if(m.id&&pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p[1](Error(JSON.stringify(m.error))):p[0](m.result)}});
const call=(method,params={})=>new Promise((ok,fail)=>{let i=++id;pending.set(i,[ok,fail]);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async expression=>{let r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function poll(e,ms=18000){let end=Date.now()+ms;while(Date.now()<end){if(await ev(e))return;await sleep(150)}throw Error('timeout:'+e)}
await call('Page.enable');await call('Runtime.enable');
let rows=[];
for(const file of ['index.html','index.en.html'])for(const width of [390,1280]){
 let height=width===390?844:850;
 await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width===390});
 await call('Page.navigate',{url:http+'/'+file+'#whole-growth'});
 await poll('document.readyState==="complete"&&document.querySelectorAll(".long-growth-grid video").length===3');
 await poll('[...document.querySelectorAll(".long-growth-grid video")].every(v=>v.readyState>=1&&v.videoWidth>0)');
 let base=await ev('({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,nav:[...document.querySelectorAll("nav a")].every(a=>document.querySelector(a.hash)),video:[...document.querySelectorAll(".long-growth-grid video")].map(v=>({src:v.currentSrc,duration:v.duration,w:v.videoWidth,h:v.videoHeight,muted:v.muted,controls:v.controls,inline:v.playsInline}))})');
 if(base.scrollWidth>width||!base.nav||base.video.some(v=>Math.abs(v.duration-12.1333)>.08||!v.muted||!v.controls||!v.inline))throw Error(JSON.stringify(base));
 for(let i=0;i<3;i++){
  await ev(`(()=>{let v=document.querySelectorAll(".long-growth-grid video")[${i}];v.scrollIntoView({block:"center"});v.pause();v.currentTime=2;return true})()`);
  await poll(`(()=>{let v=document.querySelectorAll(".long-growth-grid video")[${i}];return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-2)<.12})()`);
  await ev(`document.querySelectorAll(".long-growth-grid video")[${i}].play().then(()=>true)`);
  await poll(`document.querySelectorAll(".long-growth-grid video")[${i}].currentTime>2.2`);
  await ev(`document.querySelectorAll(".long-growth-grid video")[${i}].pause();true`);
 }
 await ev('document.querySelector(".long-growth-grid").scrollIntoView({block:"start"});true');await sleep(350);
 let shot=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(dir+'/'+file+'-'+width+'.png',Buffer.from(shot.data,'base64'));
 rows.push({...base,lang:file,actualPlayback:3});
}
console.log(JSON.stringify(rows,null,2));ws.close();
