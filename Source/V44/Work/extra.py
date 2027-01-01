from play import *
qa('extra',"""const c=document.querySelector('canvas'),out={shots:{},loops:[]}
for(let pass=0;pass<4;pass++){
 const app=new CharacterAPI(c,{manual:true,capture:true,width:780,height:840,full:pass===1})
 await app.load()
 const k=app.k,r=k.renderer.info,cam={x:0,y:0,yaw:0,pitch:.025,z:1.465,span:.30}
 const shot=(s,t,view=cam)=>{
  k.render(view,k.motion.raw(t))
  if(k.gl.getError())throw Error(s)
  out.shots[s]=c.toDataURL('image/png')
 }
 if(pass===0){
   for(const m of k.look.materials)if([47,48,49,33,37].includes(+m.uniforms.slot.value))m.visible=false
   for(const face of ['original','temporary','neutral']){
     await k.look.setFace(face)
     for(const a of [-1.43,1.43])shot(face+(a>0?'R':'L'),719,{...cam,yaw:a})
   }
   for(const m of k.look.materials)m.visible=true
   await k.look.setFace('neutral')
   for(const q of ['normal','high']){
    await app.setQuality(q)
    shot('seam'+q,719,{...cam,z:1.224,span:.36})
    shot('cuff'+q,750,{...cam,z:1.54,span:1.07})
   }
 }
 if(pass===1){
  const seq=[719,736,750,758,784,813,844,883,915,1000,1057,1058,1065,1082,1192]
  for(const f of seq){
   const m=k.motion.raw(f),M=k.motion.poseMatrices(m),h=k.data.metadata.rig[0].pivot
   const x=M[12],y=M[13],z=M[14]
   const yaw=0,span=2.03,d=1+.18*y
   shot('full'+f,f,{...cam,z:.862,span:span,yaw,x:-2*.017*840/780/span})
  }
 }
 const stats=app.stats()
 app.dispose()
 out.loops.push({n:pass,t:stats.readyMs,m:stats.assets.mode,vram:stats.textureBytes,disposed:{...r.memory},heap:performance.memory?.usedJSHeapSize})
}
clearInterval(wait);document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'""",['FaceTemp.png','FaceOriginal.png','full.gz','full.json','Material_lower_body-hd.webp','Material_upper_body-hd.webp'],names)
