// Render the actual Site engine. All panels in one output frame use the same source frame.
const screen=document.createElement('canvas'),g=screen.getContext('2d',{alpha:false})
screen.width=1600;screen.height=1050
const mint='#99ebe1',paper='#f2f6fc',fog='#b8c7db',ink='#111c2c'
const batch=[],receipt={},keys=[4,15,63,86,105,106,116,124]
let count=0
async function send(rec){
 if(rec){batch.push([rec,(job==='Reference47'||job==='History47')?'':screen.toDataURL('image/jpeg',job==='Still48'||job==='Socks48'?.98:job==='Audit48'||job==='Legacy48'?.903:.947).split(',')[1]]);count++}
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
 text('KEYSTONE   /   48',38,49,22,mint,650)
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
 Object.assign(lab.flags,{layer:'full',support:false,wire:false,triangles:false,faceSide:false,joint:-1,v46:false,v47:false,bones:false,colliders:false,pose:true,collision:true,plus:false},flags)
 Object.assign(lab.opts,{w,h})
 lab.seek(frame)
 if(lab.k.gl.getError())throw Error('WebGL2 draw failed')
 g.drawImage(lab.canvas,x,y)
 text(caption,x+21,y+36,21,accent?mint:paper,600)
}
const rad=a=>a*Math.PI/180

// Keep the primary capture immutable. Second diagnostic draw changes body color only.
function reveal(k){
 const mesh=k.support.body.mesh,normal=mesh.material,mask=normal.clone(),gl=k.gl
 mask.uniforms=normal.uniforms
 const rig=k.data.metadata.rig,shoulder=rig[37].pivot,axis=rig[41].pivot.map((x,j)=>x-shoulder[j])
 const unit=axis.map(x=>x/Math.hypot(...axis))
 mask.fragmentShader=normal.fragmentShader.replace('frag=vec4(col,1.);',`
 float s=dot(vec3(abs(restPoint.x),restPoint.yz)-vec3(${shoulder}),vec3(${unit}));
 if(region>=4&&region<=7&&s>.045&&s<.25)col=vec3(0.,1.,0.);
 else if(region>=4&&region<=7&&s>=.25&&s<.34)col=vec3(1.,0.,0.);
 else if((region==12||region==13)&&restPoint.z>.14&&restPoint.z<.42)col=vec3(0.,0.,1.);
 frag=vec4(col,1.);`)
 if(mask.fragmentShader===normal.fragmentShader)throw Error('Diagnostic shader hook not found')
 let a,b
 return ()=>{
  const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight,len=W*H*4
  if(!a||len!==a.length){a=new Uint8Array(len);b=a.slice()}
  gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,a)
  mesh.material=mask;k.renderer.render(k.scene,k.camera)
  gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,b)
  mesh.material=normal
  if(gl.getError())throw Error('Diagnostic draw failed')
  const out=[[0,W,H,-1,-1],[0,W,H,-1,-1],[0,W,H,-1,-1]]
  for(let i=0;i<len;i+=4){
    const v=b[i]>180&&b[i+1]<75&&b[i+2]<75?0:b[i+1]>180&&b[i]<75&&b[i+2]<75?1:b[i+2]>180&&b[i]<75&&b[i+1]<75?2:-1
    if(v<0||b[i+v]-a[i+v]<20&&Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))<90)continue
    const rec=out[v],x=(i>>2)%W,y=H-1-Math.floor((i>>2)/W)
    rec[0]++;rec[1]=Math.min(x,rec[1]);rec[2]=Math.min(y,rec[2]);rec[3]=Math.max(x,rec[3]);rec[4]=Math.max(y,rec[4])
  }
  return out.map(v=>v[0]?v:[0])
 }
}
async function archive(previous){
 const {CharacterRenderer}=await import('/Site/src/CharacterRenderer.js')
 const {loadCharacter}=await import('/Site/src/CharacterLoader.js')
 const canvas=document.createElement('canvas'),k=new CharacterRenderer(canvas,{aa:true,capture:true}),ctl=new AbortController()
 k.forcedReference=previous
 const base=new URL('/Site/assets/',location.href)
 await k.attach(await loadCharacter({base,full:'turn',signal:ctl.signal}),base,ctl.signal,'normal')
 const lab={canvas,k,opts:{},cam:{},flags:{},seek(f){k.size(this.opts.w,this.opts.h);k.render(this.cam,k.motion.raw(f+this.lo))},dispose(){k.dispose();ctl.abort()}}
 return lab
}
const angles=[0,90,-90,-140]
function audit(c,i,lab,mask){
 background(c,i,'完整着装  /  '+(c.lo?'历史 F'+(c.lo+i):c.id),'同帧四向   ·   躯干跟随   ·   无座具渲染')
 const views=[]
 angles.forEach((deg,j)=>{
   panel(lab,i,deg+'°   /   '+(j===3?'−12°':'0°'),38+384*j,82,372,870,{span:2.37,z:.9,yaw:rad(deg),pitch:j===3?rad(-12):0},{v47:replica})
   views.push(mask())
 })
 return {id:c.id,frame:(c.lo||1)+i,views}
}
function two(lab,i,cam,labels,flags=[{v47:true},{}]){
 for(let j=0;j<2;j++)panel(lab,i,labels[j],38+j*768,82,756,870,Array.isArray(cam)?cam[j]:cam,flags[j],j===1)
}
async function run(){
 let device
 if(job==='Legacy48'||job==='Socks48'||job==='History47'){
    const k=await archive(replica),other=job==='Socks48'?await archive(true):null,mask=reveal(k.k)
    device=k.k.device
    for(const [id,lo,frames] of [['main',701,576],['turn',1301,97]]){
      const c={id,lo,frames,fps:24,label:'历史轨道  ·  '+id}
      k.lo=lo
      if(!other){
        for(let i=0;i<frames;i++)await send(audit(c,i,k,mask))
      }else if(lo===701){
        other.lo=lo
        for(const f of [1174,1193]){
          const i=f-lo,arr=k.k.data.rigData.anim,start=i*1092
          const z=(arr[start+103*7+6]+arr[start+111*7+6])*.5
          background(c,i,'双侧袜筒  /  历史 F'+f,'展开原动作   ·   保留蒙皮与 Fit')
          for(let j=0;j<4;j++){
            const deg=j<2?0:-134,who=j%2?k:other
            panel(who,i,(j%2?'V48':'V47')+'  ·  '+deg+'°',38+768*(j%2),82+440*Math.floor(j/2),756,429,{yaw:rad(deg),pitch:.08,z,span:.77},{},j%2)
          }
          await send({name:'历史袜筒-F'+f,id,frame:f})
        }
      }
    }
    other?.dispose();k.dispose()
 }else{
   const {MotionLab}=await import('/Site/src/MotionLab.js')
   const build=()=>new MotionLab(document.createElement('canvas'),{manual:true,catalog:true,w:764,h:430}).load()
   const lab=await build(),other=job==='Wrist48'?await build():null,mask=reveal(lab.k)
   if(other)await other.select('wrist',0)
   device=lab.k.device
   for(const c of clips){
    await lab.select(c.id,0)
    const stillSet={both:[0],seat:[18,63,86,88,105,106,116,124],soft:[30],rise:[12,139],overhead:[28],guide:[14,28,42]}
    const frames=job==='Stable48'?[47,55,63,71,79,86,87,88,89]:job==='Temp48'?[c.id==='soft'?30:63]:job==='Quick48'?[63]:job==='Demo48'||job==='Still48'?(stillSet[c.id]||[Math.floor(c.frames*.5)]):job==='Smoke48'?[0,15,63,86,105,106,116,124]:Array.from({length:c.frames},(_,i)=>i)
    for(const i of frames){
      const hip=lab.take.anim[i*156*7+13],full={z:.42+hip*.43,span:1.57+Math.max(0,hip-.55)*1.22,pitch:0}
      const close={z:hip-.05,span:.92,pitch:-.07},low={...close,pitch:rad(-25)},rear={...close,pitch:rad(-20),yaw:rad(-140)}
      const four=(j,label,cam,flags={},who=lab)=>panel(who,i,label,38+768*(j%2),82+440*Math.floor(j/2),756,429,cam,flags,j%2)
      const f='F'+String(i+1).padStart(3,'0'),id=c.id
      if(['Smoke48','Audit48','Reference47'].includes(job)){await send(audit(c,i,lab,mask));continue}
      if(job==='Stable48'){
         const poses=[[0,0],[0,35],[0,-25],[45,15],[-45,15],[90,0],[180,0],[-140,-20]]
         for(const ref of [false,true]){
          background(c,i,'坐姿八向   /   '+(ref?'V47':'V48')+'  完整着装','水平角 / 俯仰角   ·   材质检查')
          for(let j=0;j<8;j++){
           const [yaw,pitch]=poses[j]
           panel(lab,i,yaw+'° / '+pitch+'°',38+384*(j%4),82+440*Math.floor(j/4),372,429,{z:hip+.028,span:1.12,yaw:rad(yaw),pitch:rad(pitch)},{v47:ref},!ref)
          }
          await send({id,frame:i+1,version:ref?47:48})
         }
         continue
      }
      if(job==='Temp48'){
         for(const yaw of (id==='soft'?[0,90]:[0,180])){
            background(c,i,'开发检查  /  '+c.label,'同帧  ·  '+yaw+'°')
            two(lab,i,{...full,z:id==='soft'?1.06:hip+.12,span:id==='soft'?1.2:1.35,yaw:rad(yaw)},['V47   自动','V48   工作版'])
            await send({id,frame:i+1,yaw})
         }
         continue
      }
      if(['Quick48','Seat48','Raw48','Wrist48','Low48'].includes(job)){
        const raw=job==='Raw48',wrist=job==='Wrist48',below=job==='Low48'
        const a=raw?{pose:false,collision:false}:wrist?{}:{v47:true}
        const label=raw?'V48  基础蒙皮':wrist?'V48  原腕轨迹':'V47  自动'
        background(c,i,'坐起全过程   /   '+(raw?'基础蒙皮与自动':wrist?'腕部对照':below?'前后低机位':'修正前后'),below?'正面  −25°    ·    后斜  −140° / −20°':wrist?'主线保留原腕轨迹    ·    右列为非默认试验':'同帧  ·  正面 0°    /    后斜 −140°')
        for(let j=0;j<2;j++){
          const cam=wrist?(j?{...close,yaw:.7}:close):below?(j?rear:low):(j?rear:full)
          const angle=j?(wrist?'  ·  侧前':'  ·  后斜'):'  ·  正面'
          four(j*2,label+angle,cam,a);four(j*2+1,(wrist?'V48  腕部 IK':'V48  自动')+angle,cam,{},other||lab)
        }
      }else if(['Proof48','Extra48'].includes(job)){
        const blind=job==='Proof48',noRef=!lab.take.previous
        background(c,i,blind?'独立新录制  /  盲测':'袖身与肩部  /  交叉检查','正面与右侧面    ·    着装一致')
        for(let j=0;j<2;j++){
          const cam={z:.89,span:2.35,yaw:rad(j*90),pitch:0}
          four(j*2,noRef?'基础蒙皮':'V47  自动',cam,noRef?{pose:false,collision:false}:{v47:true})
          four(j*2+1,'V48  自动',cam)
        }
      }else if(['Still48','Demo48'].includes(job)){
        const previous=['V47  自动','V48  自动']
        if(id==='seat'){
          if(i===63||i===124){
            for(const yaw of (i===63?[0,180]:[0])){
             const rearview=yaw!==0
             background(c,i,i===124?'自然站姿  /  起身后':'坐稳  /  '+(rearview?'正后方':'正前方'),'同帧   ·   同材质   ·   不渲染座具')
             two(lab,i,{...full,yaw:rad(yaw)},previous)
             await send({name:i===124?'自然站姿-'+f:'坐稳-'+f+(rearview?'-后视':'-前视'),id,frame:i+1,yaw})
            }
          }
          if(i===124)continue
          const caption=i<63?'下坐':i<95?'覆盖复查':'起身接触'
          background(c,i,caption+'  /  手、袖口与裙片','主线    ·    保持原腕轨迹')
          two(lab,i,{...close,yaw:rad(i===86?-140:i===88?0:24),pitch:rad(i===88?-25:-9)},previous)
          await send({name:caption+'-'+f,id,frame:i+1})
        }else{
          const past=!!lab.take.previous,aim=id==='rise'&&i===139?.33:id==='overhead'?1.3:hip+.16
          const whole={z:.89,span:2.28,yaw:0,pitch:0}
          const local={z:aim,span:id==='rise'&&i===139?.86:1.02,yaw:rad(id==='rise'?26:id==='overhead'?13:-20),pitch:.02}
          background(c,i,id==='guide'?'合成新动作  /  侧移跨身引导':id==='overhead'?'过头测试  /  F029':past?'局部复查  /  '+c.label:'独立新录制  /  '+c.label,past?'同姿态   ·   同镜头':'V48  自动   ·   正面与侧面')
          two(lab,i,!past?[whole,{...whole,yaw:Math.PI*.5}]:id==='both'?whole:local,past?previous:['正前  0°','侧面  90°'],past?[{v47:true},{}]:[{},{}])
          await send({name:((past||id==='overhead')?'实渲复查-':'新动作-合成-')+id+'-'+f,id,frame:i+1})
        }
        continue
      }else throw Error('Unknown film '+job)
      await send({id,frame:i+1})
    }
    receipt[c.id]=lab.stats()
   }
   lab.dispose();other?.dispose()
 }
 await send(null)
 return {count,device,receipt,angles,size:[1600,1050]}
}
try{document.body.textContent='RESULT'+JSON.stringify(await run())+'ENDRESULT'}
catch(e){document.body.textContent='FAIL '+e.stack}
window.finished=true;finished=true
