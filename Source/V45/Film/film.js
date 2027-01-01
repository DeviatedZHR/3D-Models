import {CharacterRenderer} from '/Site/src/CharacterRenderer.js'
import {loadCharacter} from '/Site/src/CharacterLoader.js'
let batch=[],count=0,device='',receipt={}
const canvas=document.createElement('canvas'),g=canvas.getContext('2d',{alpha:false})
canvas.width=1440;canvas.height=960
async function push(rec,last=false){
 if(rec) {batch.push([rec,canvas.toDataURL('image/jpeg',.958).split(',')[1]]);count++}
 if(batch.length&&(batch.length===8||last)){
  if(!(await fetch('/'+token,{method:'POST',body:JSON.stringify(batch)})).ok)throw Error('Frame failed')
  batch=[]
 }
}
function text(s,x,y,size,color='#edf4ff',weight=500,align='left'){
 g.font=weight+' '+size+'px "Segoe UI","Microsoft YaHei",sans-serif';g.textAlign=align;g.fillStyle=color;g.fillText(s,x,y)
}
function ground(){
 let a=g.createLinearGradient(0,0,1440,960);a.addColorStop(0,'#152235');a.addColorStop(.54,'#334560');a.addColorStop(1,'#202e45');g.fillStyle=a;g.fillRect(0,0,1440,960)
}
function titles(c,f,l,r,sub){
 g.fillStyle='#ffffff2a';g.fillRect(720,40,1,864);g.fillRect(40,915,1360,2)
 g.fillStyle='#9de2d1';g.fillRect(40,915,1360*(1+f)/c.frames,2)
 text(l,42,56,24,'#e5efff',600);text(r,764,56,24,'#9de2d1',600)
 text('KEYSTONE     /     45',42,946,18,'#b3c4db',550);text(c.label+'    ·    '+sub,720,946,19,'#edf4ff',500,'center')
 text('F '+String(f+1).padStart(3,'0')+'  /  '+c.frames+'     ·     24 fps',1398,946,18,'#c3d3e4',500,'right')
}
try{
 if(job==='Raw'||job==='Smoke'){
 const base=new URL('/Site/assets/',location.href),a=await loadCharacter({base,full:true}),k=new CharacterRenderer(document.createElement('canvas'),{capture:true})
 await k.attach(a,base,new AbortController().signal,'normal')
 k.contact=null;k.size(720,870);device=k.device
 const m=a.metadata,r=a.rigData
 m.faceAction={};r.fitKeys=[];r.fit.fill(0);r.delta.fill(0);r.weights.fill(0)
 for(const c of clips){
  r.anim=new Float32Array(await(await fetch('/Motion/'+c.id+'.bin')).arrayBuffer());r.last=null
  if(r.anim.length!==c.frames*156*7)throw Error('Bad motion '+c.id)
  m.end=m.start+c.frames-1
  for(let f=0;f<c.frames;f+=job==='Smoke'?Math.max(1,Math.floor(c.frames/6)):1){
   ground()
   for(let j=0;j<2;j++){
    k.render({span:1.91,z:.853,yaw:j?1.09:0,pitch:.025,x:0,y:0,trackRoot:true},k.motion.raw(m.start+f))
    if(k.gl.getError())throw Error('WebGL error')
    g.drawImage(k.canvas,720*j,49)
   }
   titles(c,f,'01    /    原始重定向','02    /    侧前方  62°','原始蒙皮    ·    Fit 与接触校正关闭')
   await push([c.id,f])
  }
 }
 receipt=k.stats();k.dispose()
 }else{
 const {MotionLab}=await import('/Site/src/MotionLab.js')
 const lab=await new MotionLab(document.createElement('canvas'),{manual:true,w:720,h:870}).load()
 device=lab.k.device
 let list=(job==='Single'||job==='Caps')?clips.filter(c=>c.split==='holdout'):clips
 if(job==='Switch')list=['both','happy','soft','left','back','speed','seat','young','right','both'].map(id=>clips.find(c=>c.id===id))
 const alternate=job==='Probe'?await new MotionLab(document.createElement('canvas'),{manual:true,w:720,h:870}).load():null
 if(alternate)for(const [L,variant] of [[lab,'D'],[alternate,'E']]){
   L.clips=clips.map(c=>({...c,parts:['caps','pose','collision']}))
   L.read=async(name)=>{
    let isAnim=clips.find(c=>name===c.id+'.gz')
    const r=await fetch('/Probe/'+(isAnim?'Motion/'+isAnim.id+'.bin':variant+'/'+name))
    if(!r.ok)throw Error(name)
    return isAnim?r.arrayBuffer():new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
   }
 }
 let index=0
 for(const c of list){
  if(!c)continue
  const transition=job==='Switch'&&index>0
  await lab.select(c.id,transition?.5:0)
  if(alternate)await alternate.select(c.id,0)
  let frames=job==='Plates'?Array.from({length:9},(_,i)=>Math.round(i*(c.frames-1)/8)):Array.from({length:job==='Switch'?Math.min(c.frames,54):c.frames},(_,i)=>i)
  for(const f of frames){
   ground()
   if(job==='Switch'){if(f)lab.step(1/24)}
   else lab.seek(f)
   for(let side=0;side<2;side++){
    if(alternate){
      const current=side?alternate:lab
      current.cam.yaw=.28;current.cam.z=.853;current.cam.span=1.91
      current.seek(f)
      g.drawImage(current.canvas,720*side,49)
      continue
    }
    if(job==='Pair'||job==='Plates')lab.mode(side?'auto':'raw')
    if(job==='Caps')lab.overlay({colliders:true,bones:!!side})
    lab.camera({span:1.91,z:.853,yaw:job==='Pair'||job==='Plates'?0:side?1.13:0,pitch:.025})
    if(lab.k.gl.getError())throw Error('WebGL error')
    g.drawImage(lab.canvas,720*side,49)
   }
   if(alternate)titles(c,f,'D    /    首次冻结算法','E    /    局部形变梯度约束','追加验证    ·    无专项修正')
   else if(job==='Caps')titles(c,f,'01    /    碰撞代理','02    /    骨骼与碰撞体','独立验证    ·    人体包络')
   else if(job==='Single')titles(c,f,'01    /    通用自动修正','02    /    侧前方  65°','独立验证    ·    无专项修正')
   else if(job==='Switch')titles({...c,frames:frames.length},f,'01    /    动作切换','02    /    侧前方  65°',transition&&f<12?'接管中    ·    0.50 s':'自动修正    ·    连续播放')
   else titles(c,f,'01    /    原始重定向','02    /    通用自动修正',c.split==='holdout'?'独立验证':'开发集')
   await push([c.id,f,!!lab.blend])
  }
  receipt[c.id]=lab.stats();index++
 }
 lab.dispose()
 }
 await push(null,true)
 document.body.textContent='RESULT'+JSON.stringify({count,device,receipt})+'ENDRESULT'
}catch(e){document.body.textContent='FAIL '+e.stack}
window.finished=true;finished=true
