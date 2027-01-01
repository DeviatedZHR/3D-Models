import {MotionLab} from './MotionLab.js'
import {clamp} from './math.js'

const labEl=s=>document.querySelector(s)
const labParams=new URLSearchParams(location.search)
const labManual=labParams.has('manual')
const inspectBody=document.body.hasAttribute('data-inspector')
const labOpts={moves:labParams.has('moves'),catalog:inspectBody&&!labParams.has('cross')&&!labParams.has('moves'),cross:labParams.has('cross'),manual:labManual,capture:labManual&&!labParams.has('perf'),w:+labParams.get('w')||0,h:+labParams.get('h')||0,aa:!labParams.has('noaa')}
window.labReady=(async()=>{
 const canvas=labEl('canvas'),lab=await new MotionLab(canvas,labOpts).load()
 const seek=labEl('#seek'),choose=labEl('#clip'),notice=labEl('#notice')
 const states=document.querySelectorAll('[data-state]'),pickJoint=labEl('#joint'),regions=labEl('#regions')
 const zones=['颈肩','躯干','骨盆','左上臂','右上臂','左前臂','右前臂','左手','右手','左大腿','右大腿','左小腿','右小腿','左足','右足']
 const palette=['3dd4e1','4c94db','9e85f0','f7ad47','f55c70','e8752e','ba426b','ffd68c','f5abd6','57cf91','f7d157','12a38f','db8a24','3dbdf0','e8858f']
 zones.forEach((name,i)=>{
   const el=document.createElement('span');el.textContent=name;el.style.setProperty('--swatch','#'+palette[i]);regions.append(el)
 })
 const weightIDs=new Set()
 for(const part of [lab.k.support.body,lab.k.support.shorts]){
   part.ids.forEach((id,i)=>{if(part.weights[i]>0)weightIDs.add(id)})
 }
 const primary={1:'腰腹',2:'胸廓',3:'胸部',4:'颈部'}
 const limb=['锁骨','上臂近端','上臂远端','前臂近端','前臂远端','手腕']
 const leg=['大腿近端','大腿远端','膝下','小腿','足部','脚趾','足部辅助','膝部辅助']
 for(const [side,arm,hip] of [['左',36,101],['右',63,109]]){
   limb.forEach((s,i)=>primary[arm+i]=side+s);leg.forEach((s,i)=>primary[hip+i]=side+s)
 }
 for(const label of ['躯干与四肢','手指']){
   const grp=document.createElement('optgroup');grp.label=label
   for(const id of [...weightIDs].sort((a,b)=>a-b)){
     if(!!primary[id] !== (label==='躯干与四肢'))continue
     const en=lab.rig[id].name.replace('DEF-','')
     const opt=new Option(String(id).padStart(3,'0')+' · '+(primary[id]||en),id)
     opt.title=en;grp.append(opt)
   }
   pickJoint.append(grp)
 }
 const markers=labEl('#markers'),markerList=[5,16,19,64,87,88,89,90,106,107,117,125]
 for(const f of markerList){
   const b=document.createElement('button');b.textContent='F'+String(f).padStart(3,'0');b.onclick=()=>seekTo(f-1)
   markers.append(b)
 }
 const presets=labEl('#presets')
 if(inspectBody)presets.hidden=false
 for(const [name,i,j,span] of [['全身',0,0,2.03],['肩部',36,63,.64],['左肘',39,39,.49],['左腕',41,41,.39],['腰胯',101,109,.7],['膝部',103,111,.76],['足部',105,113,.67]]){
   const b=document.createElement('button');b.textContent=name
   b.onclick=()=>{
     if(!i){labEl('#reset').click();return}
     play(false)
     const v=lab.k.look.uniforms.view.value,a=lab.anim
     const x=(a[i*7+4]+a[j*7+4])*.5+.017-a[4],y=(a[i*7+5]+a[j*7+5])*.5-a[5]
     const z=(a[i*7+6]+a[j*7+6])*.5,d=1-.18*(x*v[2]+y*v[5])
     labEl('#follow').checked=true
     lab.camera({trackRoot:true,z,span,x:-(x*v[0]+y*v[3])*2*canvas.height/(span*d*canvas.width),y:-(x*v[1]+y*v[4])*2/(span*d)})
   }
   presets.append(b)
 }
 const modes=document.querySelectorAll('[data-mode]'),layers=document.querySelectorAll('[data-layer]')
 let last=0,lastText=0,playing=false,busy=false
 const initial={...lab.cam}
 const name=()=>lab.flags.v46?'v46':lab.flags.v47?'v47':!lab.flags.pose&&!lab.flags.collision&&!lab.flags.plus?'raw':
    lab.flags.pose&&lab.flags.collision?(lab.flags.plus?'plus':'auto'):'custom'
 function controls(){
   const take=lab.take,id=name()
   const valid=take.pose&&take.collision
   const swap=labEl('#wrist')
   swap.disabled=!['seat','wrist'].includes(take.id)||!lab.clips.some(c=>c.id==='wrist')
   swap.textContent=take.id==='wrist'?'返回动捕':'腕部 IK'
   swap.classList.toggle('active',take.id==='wrist');swap.setAttribute('aria-pressed',String(take.id==='wrist'))
   labEl('#now').textContent=take.label
   labEl('#source').textContent=take.fps+' FPS'
   labEl('#group').textContent=take.sourceLabel||{dev:'开发集 / DEV',holdout:'历史留出回归',stress:'V47 关节测试',independent:'V47 独立留出',cross:'交叉检查',blind:'V48 独立留出',guide:'合成补测',wrist:'V48 腕部试验',overhead:'双臂高举测试',extra:'另行导入 / EXTRA'}[take.split]
   labEl('#state').textContent={v46:'V46 历史对照',v47:'V47 基线',raw:'V48 基础蒙皮',auto:'V48 自动修正',plus:'自动＋专项',custom:'自选修正层'}[id]
   for(const b of modes){
     b.disabled=b.dataset.mode==='v46'?!take.reference:b.dataset.mode==='v47'?!take.previous:!valid&&b.dataset.mode!=='raw'
     b.classList.toggle('active',b.dataset.mode===id);b.setAttribute('aria-pressed',String(b.dataset.mode===id))
   }
   const {layer,v46,joint,wire,faceSide,support}=lab.flags
   const oldAll=v46&&layer==='full',measure=joint!==-1
   for(const c of layers){
     const key=c.dataset.layer
     c.checked=!!lab.flags[key]
     c.disabled=key==='bones'?false:key==='colliders'?!take.caps:['pose','collision','plus'].includes(key)?v46||lab.flags.v47||!valid:
       key==='triangles'?!wire||v46:oldAll
   }
   for(const b of states){b.classList.toggle('active',b.dataset.state===layer);b.setAttribute('aria-pressed',String(b.dataset.state===layer))}
   pickJoint.value=String(joint);pickJoint.disabled=oldAll
   regions.hidden=!support||measure||faceSide||v46
   labEl('#gradient').hidden=!measure||oldAll
   labEl('#viewInfo').textContent=oldAll?'使用原皮肤、安全裤和 V46 内衬。切换身体可单独检查旧断面。':
     measure?lab.rig[joint].name+'  ·  冷色为零，暖色接近满权重。':
     faceSide?'青色为三角形正面，珊瑚色为背面。边界与反面需结合线框核查。':
     v46?'原网格按导出三角形显示。身体模式分离旧内衬，贴身模式恢复内衬和原安全裤。':
     layer==='full'?'按真实深度绘制。选身体可查看被衣料遮挡的表面。':
     '灰模显示原始体表。默认线框保留四边面，勾选三角切线查看导出拓扑。'
   labEl('#mesh-id').textContent=v46?'V46 / GLB':lab.k.support.n.toLocaleString('en-US')+' VTX'
   labEl('#why').textContent=v46?'同一帧使用上一版身体与原衣物缓存。':!valid?'仅有骨骼轨道，未载入衣物修正。':take.plus?'本片段含独立专项修正。':'姿态层同时驱动身体和服装。此片无额外专项补丁。'
   if(!v46&&take.sourceDetail)labEl('#why').textContent=take.sourceDetail
   if(lab.flags.v47)labEl('#why').textContent='V47 同一帧，载入封存的身体与服装增量。'
   markers.hidden=!['seat','wrist'].includes(take.id)
   updateMarker()
   seek.max=take.frames-1;choose.value=take.id;labEl('#end').textContent='F '+take.frames
 }
 function updateMarker(){
   if(markers.hidden)return
   const f=1+Math.round(lab.frame)
   Array.from(markers.children).forEach((b,i)=>b.setAttribute('aria-current',String(f===markerList[i])))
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
     labEl('#tri').textContent=s.triangles.toLocaleString('en-US')+' / '+s.calls
     updateMarker()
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
 if((labOpts.cross||labOpts.moves)&&other){
   other.hidden=false
   other.href='lab.html'
   other.textContent='主动作 ↗'
   labEl('#new').hidden=false
   if(labOpts.moves){labEl('#new').textContent='交叉 ↗';labEl('#new').href='lab.html?cross'}
 }
 for(const split of ['dev','holdout','cross','stress','independent','overhead','guide','blind','wrist','extra']){
   if(!lab.clips.some(c=>c.split===split))continue
   const group=document.createElement('optgroup');group.label={dev:'开发集',holdout:'历史留出回归',stress:'V47 关节测试',independent:'V47 独立留出',cross:'交叉检查',blind:'V48 独立留出',guide:'合成补测',wrist:'V48 腕部试验',overhead:'双臂高举测试',extra:'另行导入'}[split]
   for(const clip of lab.clips.filter(c=>c.split===split)){
     group.append(new Option((clip.kind==='mocap'?'动捕 · ':clip.kind==='ik'?'程序 · ':'')+clip.label+' · '+clip.frames+' 帧',clip.id))
   }
   choose.append(group)
 }
 const start=lab.clips.find(c=>c.id===(labParams.get('clip')||(inspectBody?'seat':'')))||lab.clips[0]
 lab.mode(labParams.get('mode')||(start.parts.includes('collision')?'auto':'raw'))
 await lab.select(start.id,0)
 notice.hidden=true
 if(!labManual&&canvas.clientWidth<canvas.clientHeight*.75)
    lab.camera({span:Math.max(2.03,1.38*canvas.clientHeight/canvas.clientWidth)})
 const readNum=(key,def)=>labParams.has(key)&&Number.isFinite(+labParams.get(key))?+labParams.get(key):def
 if(labParams.has('frame')||(inspectBody&&start.id==='seat'))lab.seek(readNum('frame',63))
 lab.camera({yaw:readNum('yaw',0)*Math.PI/180,pitch:readNum('pitch',lab.cam.pitch*180/Math.PI)*Math.PI/180,
   z:readNum('z',lab.cam.z),span:clamp(readNum('span',lab.cam.span),.12,6)})
 const inspectionDefault=inspectBody&&!labParams.has('plain')&&labParams.get('layer')!=='full'
 const selected=readNum('joint',-1)
 lab.overlay({support:labParams.has('support')||inspectionDefault,wire:labParams.has('wire')||inspectionDefault,
   bones:labParams.has('bones'),colliders:labParams.has('caps'),faceSide:labParams.has('normal'),triangles:labParams.has('triangles'),
   joint:weightIDs.has(selected)?selected:-1,layer:['body','under','full'].includes(labParams.get('layer'))?labParams.get('layer'):inspectBody?'body':'full'})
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
 labEl('#wrist').onclick=async()=>{
   if(busy||!['seat','wrist'].includes(lab.take.id))return
   const frame=lab.frame,target=lab.take.id==='seat'?'wrist':'seat'
   play(false);busy=choose.disabled=true;notice.hidden=false;notice.textContent='正在载入同帧对照…'
   try{await lab.select(target,0);lab.mode('auto').seek(frame);notice.hidden=true;controls();status()}
   catch(e){notice.textContent=e.message;console.error(e)}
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
 for(const b of modes)b.onclick=()=>{lab.mode(b.dataset.mode);controls();status()}
 for(const b of states)b.onclick=()=>{
   const layer=b.dataset.state
   lab.overlay(layer==='full'?{layer,joint:-1,wire:false,faceSide:false,support:false,triangles:false}:{layer})
   controls();status()
 }
 pickJoint.onchange=()=>{lab.overlay({joint:+pickJoint.value});controls();status()}
 for(const c of layers)c.onchange=()=>{
   if(['pose','collision','plus'].includes(c.dataset.layer))lab.blend=null
   const opts={[c.dataset.layer]:c.checked}
   if(c.checked&&['support','faceSide'].includes(c.dataset.layer)){
      opts.joint=-1;opts[c.dataset.layer==='support'?'faceSide':'support']=false
   }
   lab.overlay(opts);controls();status()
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
   if(e.code==='Digit6'){labEl('#wrist').click();return}
   const viewMode={Digit5:'v47',Digit1:'v46',Digit2:'raw',Digit3:'auto',Digit4:'plus'}[e.code]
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
   play(!inspectBody&&!labParams.has('frame')&&!matchMedia('(prefers-reduced-motion: reduce)').matches);requestAnimationFrame(tick)
 }
 window.lab=lab;window.dispatchEvent(new Event('labready'))
 return lab
})().catch(e=>{
 window.loadFailure=e.stack;console.error(e)
 labEl('#notice').textContent='无法载入。'+e.message
 throw e
})




