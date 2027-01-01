import {MotionLab} from './MotionLab.js'
import {clamp} from './math.js'

const labEl=s=>document.querySelector(s)
const labParams=new URLSearchParams(location.search)
const labManual=labParams.has('manual')
const labOpts={cross:labParams.has('cross'),manual:labManual,capture:labManual&&!labParams.has('perf'),w:+labParams.get('w')||0,h:+labParams.get('h')||0,aa:!labParams.has('noaa')}
window.labReady=(async()=>{
 const canvas=labEl('canvas'),lab=await new MotionLab(canvas,labOpts).load()
 const seek=labEl('#seek'),choose=labEl('#clip'),notice=labEl('#notice')
 const modes=document.querySelectorAll('[data-mode]'),layers=document.querySelectorAll('[data-layer]')
 let last=0,lastText=0,playing=false,busy=false
 const initial={...lab.cam}
 const name=()=>lab.flags.v45?'v45':!lab.flags.pose&&!lab.flags.collision&&!lab.flags.plus?'raw':
    lab.flags.pose&&lab.flags.collision?(lab.flags.plus?'plus':'auto'):'custom'
 function controls(){
   const take=lab.take,id=name()
   const valid=take.pose&&take.collision
   labEl('#now').textContent=take.label
   labEl('#source').textContent=take.fps+' FPS'
   labEl('#group').textContent=take.sourceLabel||{dev:'开发集 / DEV',holdout:'V45 留出回归 / REGRESSION',cross:'交叉检查',extra:'另行导入 / EXTRA'}[take.split]
   labEl('#state').textContent={v45:'V45 自动 · 无支撑',raw:'V46 原始 · 含支撑',auto:'V46 自动 · 含支撑',plus:'自动＋专项',custom:'自选修正层'}[id]
   for(const b of modes){
     b.disabled=b.dataset.mode==='v45'?!take.reference:!valid&&b.dataset.mode!=='raw'
     b.classList.toggle('active',b.dataset.mode===id);b.setAttribute('aria-pressed',String(b.dataset.mode===id))
   }
   for(const c of layers){
     const key=c.dataset.layer
     c.checked=lab.flags[key]&&!(lab.flags.v45&&['support','wire'].includes(key))
     c.disabled=key==='bones'?false:key==='colliders'?!take.caps:lab.flags.v45||(!valid&&!['support','wire'].includes(key))
   }
   labEl('#regions').hidden=!lab.flags.support||lab.flags.v45
   labEl('#why').textContent=lab.flags.v45?'读取 V45 原始修正，关闭新增支撑。切回 V46 查看同一姿态。':!valid?'该片段只包含原始骨骼轨道。':take.plus?'本片段含独立专项修正。':'本片段未制作专项修正。开启专项时沿用自动结果。'
   if(take.split==='cross')labEl('#why').textContent=take.sourceDetail+' 本组无 V45 对照片与专项修正。'
   seek.max=take.frames-1;choose.value=take.id;labEl('#end').textContent='F '+take.frames
 }
 function status(){
   const f=lab.frame
   labEl('#clock').textContent='F '+String(1+Math.round(f)).padStart(3,'0')
   labEl('#time').textContent=(f/lab.take.fps).toFixed(2)+' s'
   seek.value=Math.round(f)
   const now=performance.now()
   if(now-lastText>330||!playing){
     lastText=now
     const s=lab.stats(),fmt=v=>v==null?'—':v.toFixed(2)+' ms'
     if(playing||s.frames===0){
       labEl('#fps').textContent=(s.fps?s.fps.toFixed(1):'—')+' FPS'
       labEl('#cpu').textContent=fmt(s.cpu)
       labEl('#gpu').textContent=lab.timer?fmt(s.gpu):'计时不可用'
       labEl('#pct').textContent=s.p95?s.p95.toFixed(1)+' / '+s.p99.toFixed(1)+' ms':'—'
     }
     labEl('#size').textContent=canvas.width+' × '+canvas.height
   }
 }
 function play(on){
   playing=!!on;last=0
   if(on)lab.resetStats()
   labEl('#play').textContent=playing?'暂停':'播放'
 }
 function tick(now){
   if(playing&&!busy&&!document.hidden){
     if(last)lab.step(Math.min(.15,(now-last)*.001)*+labEl('#speed').value,labEl('#loop').checked)
     last=now
     if(lab.frame>=lab.take.frames-1&&!labEl('#loop').checked)play(false)
   }else last=0
   requestAnimationFrame(tick)
 }
 const other=labEl('#other')
 if(labOpts.cross&&other){
   other.hidden=false
   other.href='lab.html'
   other.textContent='返回九条主动作 ↗'
 }
 for(const split of ['dev','holdout','cross','extra']){
   if(!lab.clips.some(c=>c.split===split))continue
   const group=document.createElement('optgroup');group.label={dev:'开发集',holdout:'V45 留出回归',cross:'交叉检查',extra:'另行导入'}[split]
   for(const clip of lab.clips.filter(c=>c.split===split)){
     group.append(new Option((clip.kind==='mocap'?'动捕 · ':clip.kind==='ik'?'程序 · ':'')+clip.label+' · '+clip.frames+' 帧',clip.id))
   }
   choose.append(group)
 }
 const start=lab.clips.find(c=>c.id===labParams.get('clip'))||lab.clips[0]
 lab.mode(labParams.get('mode')||(start.parts.includes('collision')?'auto':'raw'))
 await lab.select(start.id,0)
 notice.hidden=true
 if(!labManual&&canvas.clientWidth<canvas.clientHeight*.75)
    lab.camera({span:Math.max(2.03,1.38*canvas.clientHeight/canvas.clientWidth)})
 const readNum=(key,def)=>labParams.has(key)&&Number.isFinite(+labParams.get(key))?+labParams.get(key):def
 if(labParams.has('frame'))lab.seek(readNum('frame',0))
 lab.camera({yaw:readNum('yaw',0)*Math.PI/180,pitch:readNum('pitch',lab.cam.pitch*180/Math.PI)*Math.PI/180,
   z:readNum('z',lab.cam.z),span:clamp(readNum('span',lab.cam.span),.12,6)})
 lab.overlay({support:labParams.has('support'),wire:labParams.has('wire'),bones:labParams.has('bones'),colliders:labParams.has('caps')})
 lab.onRender=labManual?null:status
 controls();status()
 choose.onchange=async()=>{
   if(busy)return
   busy=choose.disabled=true;notice.hidden=false;notice.textContent='载入动作…'
   const seconds=labEl('#fade').checked&&playing?.42:0
   try{
     await lab.select(choose.value,seconds);notice.hidden=true
     if(!lab.take.collision)lab.mode('raw')
     controls();status()
   }catch(e){choose.value=lab.take.id;notice.textContent=e.message;console.error(e)}
   finally{busy=choose.disabled=false;last=0}
 }
 function seekTo(f){play(false);lab.seek(f);status()}
 seek.oninput=()=>seekTo(+seek.value)
 labEl('#prev').onclick=()=>seekTo(Math.round(lab.frame)-1)
 labEl('#next').onclick=()=>seekTo(Math.round(lab.frame)+1)
 labEl('#play').onclick=()=>{
    if(!playing&&lab.frame>=lab.take.frames-1)lab.seek(0)
    play(!playing)
 }
 labEl('#theme').onclick=e=>e.target.textContent=document.body.classList.toggle('day')?'深色背景':'浅色背景'
 for(const b of modes)b.onclick=()=>{lab.mode(b.dataset.mode);controls()}
 for(const c of layers)c.onchange=()=>{
   if(['pose','collision','plus'].includes(c.dataset.layer))lab.blend=null
   lab.overlay({[c.dataset.layer]:c.checked});controls()
 }
 labEl('#light').oninput=e=>{lab.k.settings.light=+e.target.value*Math.PI/180;lab.render()}
 labEl('#follow').onchange=e=>lab.camera({trackRoot:e.target.checked})
 labEl('#reset').onclick=()=>{labEl('#follow').checked=true;lab.camera(initial)}
 for(const [id,yaw] of [['front',0],['side',Math.PI/2],['back',Math.PI]])
   labEl('#'+id).onclick=()=>lab.camera({yaw,pitch:.025})
 const pointers=new Map()
 const zoom=x=>lab.camera({span:clamp(x,.12,6)})
 canvas.onwheel=e=>{e.preventDefault();zoom(lab.cam.span*Math.exp(clamp(e.deltaY*.0011,-.5,.5)))}
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e)}
 const distance=()=>{const [a,b]=pointers.values();return Math.max(2,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY))}
 canvas.onpointermove=e=>{
   const old=pointers.get(e.pointerId)
   if(!old)return
   const span=pointers.size>1?distance():0
   pointers.set(e.pointerId,e)
   if(span){zoom(lab.cam.span*span/distance());return}
   const dx=e.clientX-old.clientX,dy=e.clientY-old.clientY,c=lab.cam
   if(e.shiftKey||(e.buttons&2))lab.camera({x:c.x+2*dx/canvas.clientWidth,y:c.y-2*dy/canvas.clientHeight})
   else lab.camera({yaw:c.yaw-.009*dx,pitch:clamp(c.pitch+.009*dy,-1.55,1.55)})
 }
 canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>pointers.delete(e.pointerId)
 window.addEventListener('keydown',e=>{
   if(e.target.matches?.('input,select')||e.ctrlKey||e.altKey||e.metaKey)return
   const viewMode={Digit1:'v45',Digit2:'raw',Digit3:'auto',Digit4:'plus'}[e.code]
   if(viewMode){
      const target=labEl('[data-mode="'+viewMode+'"]')
      if(!target.disabled){play(false);target.click()}
      return
   }
   if(e.target.matches?.('button')&&e.code==='Space')return
   const key={ArrowLeft:'#prev',ArrowRight:'#next',Space:'#play'}[e.code]
   if(key){e.preventDefault();labEl(key).click()}
 })
 window.addEventListener('resize',()=>lab.render())
 window.addEventListener('pagehide',e=>{if(!e.persisted){play(false);lab.dispose()}})
 if(!labManual){
   play(!labParams.has('frame')&&!matchMedia('(prefers-reduced-motion: reduce)').matches);requestAnimationFrame(tick)
 }
 window.lab=lab;window.dispatchEvent(new Event('labready'))
 return lab
})().catch(e=>{
 window.loadFailure=e.stack;console.error(e)
 labEl('#notice').textContent='无法载入。'+e.message
 throw e
})




