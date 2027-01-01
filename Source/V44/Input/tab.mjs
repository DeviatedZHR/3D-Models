// Built-in Node APIs only. A private Edge profile opens the local test site, never a user tab.
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {spawn} from 'node:child_process'

import {setTimeout as wait} from 'node:timers/promises'
process.chdir(path.dirname(fileURLToPath(import.meta.url)))
const origin=path.resolve('../Site'),ver=process.argv[2]||'priorlife'
fs.mkdirSync('Scratch',{recursive:true})
const profile=fs.mkdtempSync(path.resolve('Scratch/Edge'))
const site=pathToFileURL(origin).href+'/'
const b=spawn('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',[
 '--headless=new','--no-proxy-server','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--no-default-browser-check','--use-angle=d3d11',
 '--user-data-dir='+profile,'--remote-debugging-port=0','--window-size=1500,980',site+'mascot.html'
],{windowsHide:true,stdio:'ignore'})
const file=path.join(profile,'DevToolsActivePort'),deadline=Date.now()+14e3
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
   let n=0;do{await wait(150);if(++n%26===0)console.log(await run('[document.readyState, document.body?.className,document.visibilityState,!!window.character, location.href]')); if(n>=24||Date.now()>deadline)throw Error('timeout '+name)
     if(await run('window.loadFailure'))throw Error(await run('window.loadFailure'))
   }while(!await run('location.href==='+JSON.stringify(site+name)+'&&document.body?.classList.contains("ready")'))
   await wait(200)
 }
 await go('mascot.html')
 report.device=await run('character.stats().device')
 report.lifecycle=await run('(()=>{window.phase=[];document.addEventListener("visibilitychange",()=>{phase.push([document.visibilityState,character.actor.clock]); if(!document.hidden){const cb=character.options.onFrame;character.options.onFrame=a=>{phase.push(["first draw",a.actor.clock]);character.options.onFrame=cb}}});return character.actor.clock})()')
 await command("Page.setWebLifecycleState",{state:"frozen"});await wait(400);await command("Page.setWebLifecycleState",{state:"active"});await wait(120);await command("Emulation.setFocusEmulationEnabled",{enabled:true});await wait(200);const second=await command('Target.createTarget',{url:'about:blank',background:false})
 await wait(630);await command('Target.activateTarget',{targetId:page.id});await command('Target.closeTarget',{targetId:second.targetId});await wait(420)
 report.afterLifecycle=await run('[phase,character.actor.clock]')

 report.gl=await run('character.k.gl.getError()')
 console.log(report)
 fs.writeFileSync('Interaction'+ver+'.json',JSON.stringify(report,null,2))
 if(report.afterLifecycle[0].length<3||report.afterLifecycle[0][1][1]!==report.afterLifecycle[0][0][1]||report.afterLifecycle[0][2][1]-report.afterLifecycle[0][1][1]>.034)throw Error('lifecycle not observed')
}finally{
 clearInterval(watch);if(sock&&sock.readyState===1){sock.send(JSON.stringify({id:999999,method:'Browser.close'}));sock.close()}
 await wait(900);if(b.exitCode===null)b.kill()
 if(path.dirname(profile)===path.resolve('Scratch')&&path.basename(profile).startsWith('Edge'))fs.rmSync(profile,{force:true,recursive:true,maxRetries:6,retryDelay:200})
}