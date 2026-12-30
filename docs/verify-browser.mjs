// Run against local HTTP docs root, using a dedicated headless Chrome debugging instance.
import fs from 'node:fs/promises';
const out=process.argv[2]||'/tmp/tsg-pages-test'
const http=process.argv[3]||'http://127.0.0.1:9176'
const cdp=process.argv[4]||'http://127.0.0.1:9177'
const targets=await (await fetch(cdp+'/json/list')).json()
const ws=new WebSocket(targets.find(x=>x.type==='page').webSocketDebuggerUrl)
await new Promise((res,rej)=>{ws.addEventListener('open',res,{once:true});ws.addEventListener('error',rej,{once:true})})
let id=0;const pending=new Map()
ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const f=pending.get(m.id);pending.delete(m.id);m.error?f[1](new Error(JSON.stringify(m.error))):f[0](m.result)}})
const call=(method,params={})=>new Promise((res,rej)=>{const i=++id;pending.set(i,[res,rej]);ws.send(JSON.stringify({id:i,method,params}))})
const wait=ms=>new Promise(r=>setTimeout(r,ms))
const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
const poll=async(condition,deadline=15000)=>{
 let start=Date.now()
 while(Date.now()-start<deadline){if(await evaluate(condition))return;await wait(150)}
 throw Error('timeout '+condition)
}
const check=(condition,msg)=>{if(!condition)throw new Error(msg)}
await call('Page.enable');await call('Runtime.enable')
const report=[]
for(const filename of ['index.html','index.en.html'])for(const width of [390,1280]){
 const height=width===390?844:800
 await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width===390})
 await call('Page.navigate',{url:http+'/'+filename})
 await poll('document.readyState==="complete"&&document.querySelector("video")!==null')
 await poll('document.querySelector("video").readyState>=2'); await wait(500)
 const html=await evaluate(`(()=>{const v=document.querySelector("video");const r=v.getBoundingClientRect();return {lang:document.documentElement.lang,viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,height:innerHeight,videos:document.querySelectorAll("video").length,controls:v.controls,playsinline:v.playsInline,autoplay:v.autoplay,paused:v.paused,preload:v.preload,videoWidth:v.videoWidth,videoHeight:v.videoHeight,duration:v.duration,top:r.top,bottom:r.bottom,href:location.href,initialSource:v.currentSrc,links:[...document.querySelectorAll('nav a')].every(a=>document.querySelector(a.hash)),poster:v.poster}})()`)
 check(html.scrollWidth<=width,'horizontal overflow '+JSON.stringify(html));check(html.videos===1&&html.controls&&html.playsinline&&!html.autoplay&&html.paused&&html.preload==='metadata','bad video setup')
 check(html.videoWidth===1080&&html.videoHeight===1440&&Math.abs(html.duration-13.5)<.001,'video metadata');check(html.links,'broken nav');check(html.top<height,'not front-loaded')
 const screen=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(out+'/'+filename+'-'+width+'.png',Buffer.from(screen.data,'base64'))
 // Exercise the actual language selector and a user-gesture play/pause, then seek to cedar.
 await evaluate('document.querySelector("[data-watch-lang=clean]").click(); true')
 await poll('document.querySelector("video").readyState>=1&&document.querySelector("video").currentSrc.includes("comparison-clean.mp4")')
 check(await evaluate('document.querySelector("[data-watch-lang=clean]").getAttribute("aria-pressed")==="true"&&document.querySelector("video").paused'),'selector failed')
 await evaluate('document.querySelector("video").play().then(()=>true)')
 await poll('document.querySelector("video").currentTime>0.15')
 await evaluate('document.querySelector("video").pause(); document.querySelector("[data-watch-lang=en]").click(); true')
 await poll('document.querySelector("video").readyState>=1&&document.querySelector("video").currentSrc.includes("comparison-en.mp4")')
 await evaluate('document.querySelector("video").currentTime=11; true');await poll('!document.querySelector("video").seeking&&document.querySelector("video").readyState>=2&&Math.abs(document.querySelector("video").currentTime-11)<0.05');await wait(750)
 await evaluate('document.querySelector("video").scrollIntoView({block:"center"});true')
 await wait(400);const shot=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(out+'/'+filename+'-'+width+'-playback.png',Buffer.from(shot.data,'base64'))
 report.push({...html,width,filename,languageSwitch:true,actualPlayback:true,seek:true,seekTime:await evaluate('document.querySelector("video").currentTime'),decodedFrames:await evaluate('document.querySelector("video").getVideoPlaybackQuality().totalVideoFrames')})
}
await fs.writeFile(out+'/browser-audit.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2))
ws.close()
