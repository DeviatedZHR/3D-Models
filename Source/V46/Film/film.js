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
 text('KEYSTONE     /     46',42,946,18,'#b3c4db',550);text(c.label+'    ·    '+sub,720,946,18,'#edf4ff',500,'center')
 text('F '+String(f+1).padStart(3,'0')+'  /  '+c.frames+'     ·     24 fps',1398,946,18,'#c3d3e4',500,'right')
}
try{
 const {MotionLab}=await import('/Site/src/MotionLab.js')
 const lab=await new MotionLab(document.createElement('canvas'),{manual:true,w:720,h:870}).load()
 device=lab.k.device
 const cross=job==='Cross'||job==='Check'
 if(cross){
  lab.clips=clips.map(c=>({...c,parts:['pose','collision','caps'],reference:null}))
  lab.read=async name=>{
   const isAnim=clips.find(c=>name===c.id+'.gz')
   const url='/Check/'+(isAnim?isAnim.id+'.bin':'lab/'+name)
   const r=await fetch(url);if(!r.ok)throw Error(url)
   return isAnim?r.arrayBuffer():new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  }
 }
 for(const c of clips){
  await lab.select(c.id,0)
  const keys=[15,63,106,116,124]
  let focus=job==='Poses'||job==='Quick'||job==='Web',full=Array.from({length:c.frames},(_,i)=>i)
  let frames=focus?keys:job==='Check'?Array.from({length:7},(_,i)=>Math.round((c.frames-1)*i/6)):full
  let cams=job==='Poses'?[[0,.025],[-45,.025],[45,.025],[90,.025],[-90,.025],[180,.025],[0,.46],[0,-.23]]:job==='Quick'?[[0,.025],[62,.06]]:[[0,.025]]
  for(const [az,el] of cams)for(const f of frames){
   ground();lab.seek(f)
   if(job==='Web'){
    lab.mode('auto');lab.camera({span:1.92,z:.825,yaw:0,pitch:0})
    batch.push([[c.id,f],lab.canvas.toDataURL('image/png').split(',')[1]]);count++
    await push(null,true);continue
   }
   const multi=job==='Multi'||cross
   for(let s=0;s<2;s++){
    const a=multi?(s?(cross?65:((f/124)*250-125)):0):az
    const pitch=multi&&s?.18:el
    const viewZ=job==='Web'?.74:focus?lab.take.anim[f*156*7+13]+.09:.825
    lab.mode(s||multi?'auto':job==='Raw'?'raw':'v45')
    lab.camera({span:job==='Web'?1.72:focus?1.41:1.92,z:viewZ,yaw:a*Math.PI/180,pitch})
    if(lab.k.gl.getError())throw Error('WebGL error')
    g.drawImage(lab.canvas,720*s,49)
   }
   titles(c,f,multi?'01    /    正面':job==='Raw'?'01    /    V46 原始重定向':'01    /    V45 自动修正',multi?(cross?'02    /    侧前 65°':'02    /    环绕观察'):'02    /    V46 内衬与裙摆支撑',cross?(c.id==='chair'||c.id==='lift'?'骨架测试':'动捕'):(focus?'方位 '+az+'°　俯仰 '+Math.round(el*180/Math.PI)+'°':'无逐帧专项'))
   await push([c.id,f,az,el])
  }
  receipt[c.id]=lab.stats()
 }
 lab.dispose();await push(null,true)
 document.body.textContent='RESULT'+JSON.stringify({count,device,receipt})+'ENDRESULT'
}catch(e){document.body.textContent='FAIL '+e.stack}
window.finished=true;finished=true


