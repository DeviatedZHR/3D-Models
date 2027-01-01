// Render the actual Site engine. All panels in one output frame use the same source frame.
const screen=document.createElement('canvas'),g=screen.getContext('2d',{alpha:false})
screen.width=1600;screen.height=1050
const mint='#99ebe1',paper='#f2f6fc',fog='#b8c7db',ink='#111c2c'
const batch=[],receipt={},keys=[4,15,63,86,105,106,116,124]
let count=0
async function send(rec){
 if(rec){batch.push([rec,screen.toDataURL('image/jpeg',job==='Structure'?.984:.957).split(',')[1]]);count++}
 if(batch.length&&(!rec||batch.length>=6)){
   const ack=await fetch('/'+token,{method:'POST',body:JSON.stringify(batch)})
   if(!ack.ok)throw Error('Frame '+count)
   batch.length=0
 }
}
function text(t,x,y,size,color=paper,weight=500,align='left'){
 g.font=weight+' '+size+'px "Segoe UI","Microsoft YaHei",sans-serif'
 g.textAlign=align;g.fillStyle=color;g.fillText(t,x,y)
}
function rect(x,y,w,h,color){
 g.fillStyle=color;g.fillRect(x,y,w,h)
}
function background(c,i,title,sub){
 rect(0,0,1600,1050,ink)
 text('KEYSTONE   /   47',38,49,22,mint,650)
 text(title,275,51,29,paper,650);text(sub,1558,50,21,fog,500,'right')
 rect(38,980,1524,2,'#3d5167')
 rect(38,980,1524*(i+1)/c.frames,2,mint)
 text(c.label,38,1023,23,paper)
 text('THREE.JS    /    WEBGL 2     ·     '+c.fps+' FPS',800,1021,18,fog,550,'center')
 text('F '+String(i+1).padStart(3,'0')+'   /   '+c.frames,1562,1023,24,mint,650,'right')
}
function panel(lab,frame,caption,x,y,w,h,cam,flags={},accent=false){
 const colors=g.createLinearGradient(x,y,x+w,y+h)
 colors.addColorStop(0,'#1c2c42');colors.addColorStop(.6,'#31455f');colors.addColorStop(1,'#24344a')
 g.fillStyle=colors;g.beginPath();g.roundRect(x,y,w,h,14);g.fill()
 Object.assign(lab.cam,{x:0,y:0,trackRoot:true,pitch:.022,yaw:0,z:.827,span:1.96},cam)
 Object.assign(lab.flags,{layer:'full',support:false,wire:false,triangles:false,faceSide:false,joint:-1,v46:false,bones:false,colliders:false,pose:true,collision:true,plus:false},flags)
 Object.assign(lab.opts,{w,h})
 lab.seek(frame)
 if(lab.k.gl.getError())throw Error('WebGL2 draw failed')
 g.drawImage(lab.canvas,x,y)
 text(caption,x+21,y+36,21,accent?mint:paper,600)
}
const rad=a=>a*Math.PI/180
try{
 const {MotionLab}=await import('/Site/src/MotionLab.js')
 const lab=await new MotionLab(document.createElement('canvas'),{manual:true,catalog:true,w:764,h:430}).load()
 for(const c of clips){
   await lab.select(c.id,0)
   const all=Array.from({length:c.frames},(_,i)=>i)
   const frames=job==='Quick'?[63]:job==='Structure'?(c.id==='seat'?keys:[0,34,80,114,160]):all
   for(const i of frames){
     const hip=lab.take.anim[i*156*7+13],u=i/(c.frames-1)
     const joint={reach:39,squat:101,twist:2}[c.id],bone=joint!==undefined?lab.rig[joint].name:''
     const orbit=rad(-48+u*306)
     const three=(idx,title,cam,flags)=>panel(lab,i,title,38+512*idx,82,500,870,cam,flags,idx===1)
     const four=(idx,title,cam,flags)=>panel(lab,i,title,38+768*(idx%2),82+440*Math.floor(idx/2),756,429,cam,flags,idx%2)
     if(['Quick','Seat','Raw'].includes(job)){
       const raw=job==='Raw',a=raw?{pose:false,collision:false}:{v46:true}
       background(c,i,'坐起全过程　 /　'+(raw?'原始与自动':'同帧对照'),'正面  0°   ·   右后方  143°   /   低机位  −12°')
       const label=raw?'V47  原始':'V46  自动'
       for(let j=0;j<2;j++){
         const cam=j?{yaw:rad(143),pitch:rad(-12),z:hip-.046,span:.91}:{span:1.54+Math.max(0,hip-.55)*1.18,z:.42+hip*.43}
         const pos=j?'  ·  后侧':'  ·  正面'
         four(j*2,label+pos,cam,a)
         four(j*2+1,'V47  自动'+pos,cam,{})
       }
     }else if(job==='Layers'){
       const cam={yaw:orbit,pitch:.12*Math.sin(u*2*Math.PI),span:2.14,z:.8}
       background(c,i,'分层环绕　 /　从体表到外衣','同一姿态与相机    ·    '+Math.round(orbit*180/Math.PI)+'°')
       three(0,'01   体表分区',cam,{layer:'body',support:true})
       three(1,'02   贴身衣物',cam,{layer:'under'})
       three(2,'03   完整着装',cam,{})
     }else if(job==='Joints'){
       const cam={span:2.23,yaw:rad(c.id==='squat'?69:c.id==='reach'?42:17),z:.81,pitch:.055}
       background(c,i,'关节测试　 /　'+bone,'骨骼权重    ·    深蓝  0     青绿  0.5     橙红  1')
       three(0,'01   分区与拓扑',cam,{layer:'body',wire:true,support:true})
       three(1,'02   单骨影响',cam,{layer:'body',joint})
       three(2,'03   完整着装',cam,{})
     }else if(job==='Proof'){
       background(c,i,'独立留出动作　 /　未参与调参','体表与代理同步播放    ·    正面与侧面')
       three(0,'01   完整着装',{span:2.24},{})
       three(1,'02   人体碰撞体',{span:2.24,yaw:rad(45)},{layer:'under',colliders:true})
       three(2,'03   侧面',{span:2.24,yaw:rad(90)},{})
     }else if(job==='Structure'){
       const aim=c.id==='seat'?hip+.02:lab.take.anim[i*156*7+36*7+6]-.066
       const cam={z:aim,span:c.id==='seat'?.85:.77,yaw:rad(c.id==='seat'?38:23),pitch:.12}
       background(c,i,'拓扑对照　 /　'+(c.id==='seat'?'腰胯与膝关节':'肩肘与前臂'),'V46  导出三角形    ·    V47  编辑环线')
       four(0,'V46  身体',cam,{wire:true,layer:'body',v46:true})
       four(1,'V47  身体',cam,{wire:true,layer:'body'})
       four(2,'V46  贴身衣物',cam,{layer:'under',v46:true})
       four(3,'V47  贴身衣物',cam,{layer:'under'})
     }
     await send([c.id,i])
   }
   receipt[c.id]=lab.stats()
 }
 await send(null)
 const device=lab.k.device;lab.dispose()
 document.body.textContent='RESULT'+JSON.stringify({count,device,receipt})+'ENDRESULT'
}catch(e){document.body.textContent='FAIL '+e.stack}
window.finished=true;finished=true

