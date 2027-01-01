import {clamp} from './math.js'
import {CharacterAPI} from './CharacterAPI.js'
const ui=x=>document.querySelector(x), each=(x,cb)=>document.querySelectorAll(x).forEach(cb)
const urlFlags=new URLSearchParams(location.search),classic=false,isPet=!!ui('#buddy')
const closePoster=()=>document.body.classList.remove('still')
const turn=!classic&&urlFlags.has('turn'),allFrames=turn||(!classic&&urlFlags.has('full')),minFrame=turn?1301:allFrames?701:719,maxFrame=turn?1397:allFrames?1276:883
let replay=false,cursor=minFrame,showAt=0
function status(s){
 if(isPet)return
 const t=performance.now()
 if(t>=showAt){
   const r=s.stats()
   ui('#fps').textContent=r.fps?r.fps.toFixed(0):'—'
   ui('#runtime').textContent=(s.frame!=null?'F'+Math.round(s.frame):s.actor.mood.toUpperCase())+'   /   '+r.calls+' DRAWS'
   ui('#details').textContent=[r.device,s.canvas.width+' × '+s.canvas.height+'   /   '+r.calls+' draw',r.triangles+' tris   ·   CPU '+r.cpuMs.toFixed(2)+' ms',r.mode||r.assets.mode,(r.uploads/1024).toFixed(0)+' KiB / 帧 · AA '+(r.antiAlias?'开':'关')].join('\n')
   showAt=t+360
 }
 if(replay)ui('#num').textContent='F'+Math.round(s.frame)
}
const character=window.character=new CharacterAPI(ui('canvas'),{mascot:isPet,hit:ui('#hit'),aa:!urlFlags.has('noaa'),legacy:classic,full:turn?'turn':allFrames,manual:urlFlags.has('probe'),onFrame:status})
function click(id,cb){ui('#'+id).addEventListener('click',cb)}
function setup(){
 if(isPet){
   function showPet(b){ui('#buddy').hidden=!b;ui('#restore').hidden=b;character.setVisible(b)}
   click('dismiss',()=>showPet(false));click('restore',()=>showPet(true))
   click('bigger',()=>character.zoom(.89));click('smaller',()=>character.zoom(1.12))
   click('hello',()=>{showPet(true);character.play('wave')})
   return
 }
 const settings=character.k.settings
 each('[data-cloth]',b=>{b.disabled=classic;b.onchange=()=>settings[b.dataset.cloth]=b.checked})
 const shell=ui('#show-support'),wire=ui('#show-wire')
 shell.disabled=wire.disabled=classic
 shell.onchange=wire.onchange=()=>character.k.support?.show(true,shell.checked,wire.checked)
 if(!classic){
   shell.checked=urlFlags.has('support');wire.checked=urlFlags.has('wire')
   shell.onchange()
 }
 ui('#swing').onchange=e=>character.secondary.mode=e.target.value
 if(allFrames){
   ui('#seek').min=minFrame;ui('#seek').max=maxFrame;ui('#seek').value=minFrame
   ui('h1').textContent=turn?'独立转身':'全片回归';character.setView('full').sample(minFrame)
   ui('#num').textContent='F'+minFrame
   each('[data-cam]',s=>s.classList.toggle('chosen',s.dataset.cam==='full'))
 }
 if(classic){ui('h1').textContent='V41 对照';ui('#skin').value='temporary';ui('#look').value='retro'}
 function playMode(b){
   replay=b;ui('#run').textContent=b?'暂停':'原速'
 }
 const pick=f=>{
   cursor=clamp(Math.round(f),minFrame,maxFrame)
   character.sample(cursor);ui('#seek').value=cursor;ui('#num').textContent='F'+cursor
 }
 if(urlFlags.has('frame')){
   const f=Number(urlFlags.get('frame'))
   if(Number.isFinite(f)&&f>=minFrame&&f<=maxFrame){pick(f);ui('.drawer').hidden=false}
 }
 function viewSeam(side){
   if(749<minFrame||749>maxFrame)return
   pick(749);character.setView('eye')
   Object.assign(character.cam,{pitch:0,yaw:side?Math.PI/2:0,z:1.282,span:.715,x:0,y:0})
   each('[data-cam]',b=>b.classList.remove('chosen'))
   ui('.drawer').hidden=true
 }
 if(minFrame<=749&&749<=maxFrame){
   click('seamSide',()=>viewSeam(true));click('seamFront',()=>viewSeam(false))
   if(urlFlags.has('seam'))viewSeam(urlFlags.get('seam')==='side')
 }else ui('#seamBtns').hidden=true
 function interactive(){playMode(false);character.sample(null);ui('#num').textContent='实时'}
 const origStep=character.step.bind(character)
 character.step=dt=>{
   if(replay){
     cursor+=24*dt
     if(cursor>=maxFrame){cursor=maxFrame;playMode(false);ui('#num').textContent='F'+maxFrame}
     character.sample(cursor);ui('#seek').value=Math.round(cursor)
   }
   return origStep(dt)
 }
 // Orbit, zoom and seek remain independent of the performance state.
 const choose=(key,cb)=>each('[data-'+key+']',b=>b.onclick=()=>{
    each('[data-'+key+']',s=>s.classList.toggle('chosen',s===b));cb(b.dataset[key])
 })
 choose('move',s=>{interactive();character.play(s);if(s==='idle')ui('[data-face=neutral]').click()})
 choose('face',s=>{interactive();character.setExpression(s)})
 choose('cam',s=>character.setView(s))
 click('reset',()=>{
   if(!ui('[data-cam].chosen')){ui('[data-cam="half"]').click()}
   Object.assign(character.cam,{pitch:.025,yaw:0,x:0,y:0});character.setView(character.view)
 })
 click('mouth',()=>{interactive();const b=!character.expression.speaking;character.setSpeaking(b);ui('#mouth').setAttribute('aria-pressed',String(b));ui('#mouth').textContent=b?'停止口型':'试播口型'})
 click('theme',()=>{ui('#theme').textContent=document.body.classList.toggle('day')?'浅色':'深色'})
 click('panel',()=>ui('.drawer').hidden=!ui('.drawer').hidden);click('close',()=>ui('.drawer').hidden=true)
 click('aa',()=>{const u=new URL(location.href);if(u.searchParams.has('noaa'))u.searchParams.delete('noaa');else u.searchParams.set('noaa','1');location.href=u.href})
 for(const key of ['light','ambient','rim','line'])ui('#'+key).oninput=e=>settings[key]=+e.target.value*(key==='light'?Math.PI/180:1)
 ui('#skin').onchange=e=>character.k.look.setFace(e.target.value)
 ui('#look').onchange=e=>Object.assign(settings,{retro:e.target.value==='retro',clothPaint:e.target.value==='paint',toon:e.target.value!=='basic'})
 ui('#quality').onchange=e=>{
   const v=e.target.value
   if(v==='still')ui('.poster').src='poster.png';document.body.classList.toggle('still',v==='still')
   character.setVisible(v!=='still');if(v!=='still')character.setQuality(v)
 }
 ui('#seek').oninput=e=>{playMode(false);pick(+e.target.value)}
 click('next',()=>{playMode(false);pick(cursor+1)})
 click('back',()=>{playMode(false);pick(cursor-1)})
 click('run',()=>{if(!replay&&cursor>=maxFrame)cursor=minFrame;playMode(!replay);pick(cursor)})
 click('live',interactive)
 window.addEventListener('keydown',e=>{
   if(e.target.matches('input,button,select'))return
   if(e.key==='Escape')ui('.drawer').hidden=true
   if(e.key==='ArrowLeft')ui('#back').click()
   if(e.key==='ArrowRight')ui('#next').click()
 })
}
character.load().then(()=>{
 setup();document.body.classList.add('ready');window.dispatchEvent(new Event('keystoneready'))
}).catch(e=>{
 window.loadFailure=e.stack;console.error(e);document.querySelector('.poster').src='poster.png';document.body.classList.add('still','failed')
 ui('.loading').textContent='静态预览 · 请检查 WebGL 2 与本地资源'
 if(isPet){click('dismiss',()=>{ui('#buddy').hidden=true;ui('#restore').hidden=false});click('restore',()=>{ui('#buddy').hidden=false;ui('#restore').hidden=true})}
})
window.addEventListener('pagehide',e=>{if(!e.persisted)character.dispose()})
