// Built-in Node APIs only. A private Edge profile opens the local test site, never a user tab.
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {spawn} from 'node:child_process'

import {setTimeout as wait} from 'node:timers/promises'
process.chdir(path.dirname(fileURLToPath(import.meta.url)))
const origin=path.resolve('../Site'),ver=process.argv[2]||'44'
fs.mkdirSync('Scratch',{recursive:true})
const profile=fs.mkdtempSync(path.resolve('Scratch/Edge'))
const site=pathToFileURL(origin).href+'/'
const b=spawn('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',[
 '--headless=new','--no-proxy-server','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--no-default-browser-check','--use-angle=d3d11',
 '--user-data-dir='+profile,'--remote-debugging-port=0','--window-size=1500,980',site+'mascot.html'
],{windowsHide:true,stdio:'ignore'})
const file=path.join(profile,'DevToolsActivePort'),deadline=Date.now()+85e3
let sock,stage='launch'
const watch=setInterval(()=>{console.log('test stage',stage);if(Date.now()>deadline){sock?.close();b.kill();process.exit(1)}},6e3)
try {
 while(!fs.existsSync(file)&&Date.now()<deadline)await wait(50)
 stage="port";const port=fs.readFileSync(file,'utf8').split(/\s/)[0]
 let page;for(let i=0;i<30&&!page;i++){await wait(1250);page=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.type==='page'&&x.url===site+'mascot.html')} if(!page)throw Error('test page not opened')
 stage='new';sock=new WebSocket(page.webSocketDebuggerUrl)
 await new Promise(resolve=>sock.onopen=resolve)
 stage="connect";const pending=new Map();let seq=0
 const command=(method,params={})=>new Promise((accept,reject)=>{
   stage=method+" "+(params.expression||params.url||"").slice(0,100);const id=++seq;pending.set(id,{accept,reject});sock.send(JSON.stringify({id,method,params}))
 })
 sock.onclose=()=>{for(const item of pending.values())item.reject(Error('connection closed in '+stage))};sock.onmessage=e=>{let {id,result,error}=JSON.parse(e.data);if(!id)return
   const a=pending.get(id);pending.delete(id);if(error)a.reject(Error(error.message));else a.accept(result)}
 async function run(expression){
   const {result,exceptionDetails}=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})
   if(exceptionDetails)throw Error(expression+' '+(exceptionDetails.exception?.description||exceptionDetails.text))
   return result.value
 }
 const report={agent:(await command('Browser.getVersion')).product}
 async function go(name){
   if(name!=='mascot.html')await run('location.href='+JSON.stringify(site+name));console.log('go',name)
   let n=0;do{await wait(150);if(++n%26===0)console.log(await run('[document.readyState, document.body?.className,document.visibilityState,!!window.character, location.href]')); if(n>=40||Date.now()>deadline)throw Error('timeout '+name)
     if(await run('window.loadFailure'))throw Error(await run('window.loadFailure'))
   }while(!await run('location.href==='+JSON.stringify(site+name)+'&&document.body?.classList.contains("ready")'))
   await wait(200)
 }
 const mouse=(type,[x,y],buttons)=>command('Input.dispatchMouseEvent',{type,x,y,button:type==='mouseMoved'&&!buttons?'none':'left',buttons,clickCount:type==='mouseMoved'?0:1})
 const drag=async(a,c)=>{await mouse('mouseMoved',a,0);await mouse('mousePressed',a,1)
   for(let i=1;i<=5;i++)await mouse('mouseMoved',a.map((v,j)=>Math.round(v+(c[j]-v)*i/5)),1)
   await mouse('mouseReleased',c,0);await wait(75)}
 const tap=async a=>{await mouse('mousePressed',a,1);await mouse('mouseReleased',a,0);await wait(75)}
 const touch=async (a,c)=>{
   for(const [t,pos] of [['touchStart',a],['touchMove',c],['touchEnd',null]]){
     await command('Input.dispatchTouchEvent',{type:t,touchPoints:pos?[{x:pos[0],y:pos[1]}]:[]})
     await wait(50)
   }}
 const box=()=>run('(()=>{let b=character.canvas.getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()')
 const pt=([x,y,w,h],a,b)=>[Math.round(x+a*w),Math.round(y+b*h)]
 const delta=(a,b)=>b.slice(0,2).map((x,i)=>+(x-a[i]).toFixed(3))
 const central=async()=>await run('(()=>{let b=character.canvas.getBoundingClientRect();for(let q of [.30,.36,.42,.5,.55,.15])for(let k of [.5,.46,.54,.4,.6]) {let x=Math.round(b.left+k*b.width),y=Math.round(b.top+q*b.height);if(document.elementFromPoint(x,y).id==="hit"&&character.input.opaqueAt({clientX:x,clientY:y}))return [x,y]}throw Error("no visible hit")})()')
 const offset=(a,x,y)=>[a[0]+x,a[1]+y]
 await go('mascot.html')
 report.device=await run('character.stats().device')
 const a=await box(),pt0=pt(a,.3,.035)
 report.box=a;report.blank=pt0
 await run("(()=>{const t=document.createElement('a');t.href='#notes';t.id='under';Object.assign(t.style,{position:'fixed',zIndex:3,left:'"+(pt0[0]-19)+"px',top:'"+(pt0[1]-14)+"px',width:'38px',height:'28px'});t.textContent='test';t.onclick=e=>{window.hitUnder=e.isTrusted;e.preventDefault()};document.body.append(t)})()")
 report.blankTarget=await run('document.elementFromPoint('+pt0+').id')
 await drag(pt0,offset(pt0,-67,-31));report.blankDrag=delta(a,await box())
 await tap(pt0);report.linkClicked=await run('!!window.hitUnder')
 const y0=await run('scrollY')
 await command('Input.dispatchMouseEvent',{type:'mouseWheel',x:pt0[0],y:pt0[1],deltaX:0,deltaY:165})
 await wait(660);report.scroll=await run('scrollY')-y0
 const hit=await central()
 await drag(hit,offset(hit,-87,-65));const a1=await box();report.solidDrag=delta(a,a1)
 await command('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:1})
 let hit2=await central();await touch(hit2,offset(hit2,-45,-28));report.touchDrag=delta(a1,await box())
 const a2=await box(),gap=pt(a2,.30,.035);await touch(gap,offset(gap,0,-42));report.blankTouch=delta(a2,await box())
 await command('Emulation.setTouchEmulationEnabled',{enabled:false})
 report.beforePause=await run('(()=>{character.setVisible(false);return character.actor.clock})()')
 await wait(425)
 report.paused=await run('character.actor.clock')
 report.resume=await run('new Promise(resolve=>{const cb=character.options.onFrame;character.options.onFrame=a=>{a.options.onFrame=cb;resolve(a.actor.clock)};character.setVisible(true)})')
 report.resumeStep=report.resume-report.paused
 await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,mobile:true,deviceScaleFactor:2})
 await command('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:1})
 await wait(300)
 const mob=await box(),a3=pt(mob,.30,.035);report.mobile=mob;report.mobileBlankTarget=await run('document.elementFromPoint('+a3+').id')
 await touch(a3,offset(a3,0,-60));report.mobileBlank=delta(mob,await box())
 const a4=await central()
 await touch(a4,offset(a4,-40,-42));report.mobileDrag=delta(mob,await box())
 await command('Emulation.clearDeviceMetricsOverride');await command('Emulation.setTouchEmulationEnabled',{enabled:false})
 await go('index.html')
 const frm=await run('(()=>{character.sample(750);return [character.frame,character.cam.yaw,character.cam.span,character.k.settings.light]})()')
 const bg=pt(await box(),.1,.28);await drag(bg,offset(bg,88,30));await command('Input.dispatchMouseEvent',{type:'mouseWheel',x:bg[0],y:bg[1],deltaY:70,deltaX:0});await wait(100)
 report.fixedBefore=frm
 report.fixedAfter=await run('(()=>{const e=document.querySelector("#light");e.value=39;e.dispatchEvent(new Event("input"));return [character.frame,character.cam.yaw,character.cam.span,character.k.settings.light]})()')


 report.expressions=await run('(async()=>{\
 let a=character, wait=ms=>new Promise(r=>setTimeout(r,ms)), b={};a.sample(null).lookAt(.62,-.12);a.actor.nextBlink=a.actor.clock+.25;\
 let max=0,seen=0;const start=a.actor.clock;while(a.actor.clock<start+.88){max=Math.max(max,Math.min(...a.pose.eyes));seen++;await wait(16)};\
 b.natural={bothMax:max,after:a.pose.eyes,N:seen};a.actor.nextBlink=1e3;\
 for(let e of ["left","right","neutral"]){a.setExpression(e);await wait(520);b[e]={gaze:a.pose.face.slice(2),eyelids:a.pose.eyes}};\
 a.setViseme({aa:.52,ee:.14,oh:.2});await wait(380);b.mouth=a.pose.visemes;a.setSpeaking(false);\
 a.secondary.mode="tip-test";a.lookAt(-1,.83);let tip=0;for(let i=0;i<14;i++){await wait(18);tip=Math.max(tip,Math.abs(a.pose.tip?.angle||0))}b.tipMax=tip;\
 a.play("wave");await wait(240);a.play("bow");a.play("wave");a.touch("side",1);b.queued=[a.actor.gesture?.name,a.actor.pending,a.actor.reaction?.name];\
 const t=a.actor.clock;let delta=0,flight=0,frames=0,last=0,bow=false,maxFrame=0,stable=false;while(a.actor.clock<t+9){\
 let f=a.pose.take[0];delta=Math.max(delta,Math.abs(a.pose.flow-last));last=a.pose.flow;frames++;\
 if(a.pose.action>.65)flight=Math.max(flight,Math.abs(a.pose.tip?.angle||0));if(a.actor.gesture?.name==="bow")bow=true;maxFrame=Math.max(maxFrame,f);\
 if(bow&&!a.actor.gesture&&a.actor.clock>t+7.75){stable=true;break}await wait(16)};\
 b.switches={frames,peakIdleDelta:delta,maxActiveTip:flight,bow,maxFrame,stable,end:a.pose.take};return b})()')
 report.lifecycle=await run('(()=>{window.phase=[];document.addEventListener("visibilitychange",()=>{phase.push([document.visibilityState,character.actor.clock]); if(!document.hidden){const cb=character.options.onFrame;character.options.onFrame=a=>{phase.push(["first draw",a.actor.clock]);character.options.onFrame=cb}}});return character.actor.clock})()')
 const second=await command('Target.createTarget',{url:'about:blank',background:false})
 await wait(630);await command('Target.activateTarget',{targetId:page.id});await command('Target.closeTarget',{targetId:second.targetId});await wait(420)
 report.afterLifecycle=await run('[phase,character.actor.clock]')

 report.gl=await run('character.k.gl.getError()')
 console.log(report)
 fs.writeFileSync('Interaction'+ver+'.json',JSON.stringify(report,null,2))
 if(report.afterLifecycle[0].length<3||report.afterLifecycle[0][1][1]!==report.afterLifecycle[0][0][1]||report.afterLifecycle[0][2][1]-report.afterLifecycle[0][1][1]>.034||!report.expressions.switches.stable||report.expressions.switches.maxActiveTip!==0||report.expressions.natural.bothMax<.85||report.blankTarget!=='under'||!report.linkClicked||report.scroll<1||[report.mobileBlank,report.blankTouch,report.blankDrag].flat().some(x=>x!==0)||[report.solidDrag,report.mobileDrag,report.touchDrag].some(a=>Math.abs(a[0])<=20)||report.paused!==report.beforePause||report.resumeStep>.034||report.fixedAfter.some((x,i)=>i?x===frm[i]:x!==frm[i])||report.gl)throw Error('test failed')
}finally{
 clearInterval(watch);if(sock&&sock.readyState===1){sock.send(JSON.stringify({id:999999,method:'Browser.close'}));sock.close()}
 await wait(900);if(b.exitCode===null)b.kill()
 if(path.dirname(profile)===path.resolve('Scratch')&&path.basename(profile).startsWith('Edge'))fs.rmSync(profile,{force:true,recursive:true,maxRetries:6,retryDelay:200})
}