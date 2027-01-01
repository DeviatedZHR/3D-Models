const out={frames:[],stats:[]}
for(const mode of passList){
 const version=mode==='B'?43:44,site='/V'+version+'/Site/'
 const {loadCharacter}=await import(site+'src/CharacterLoader.js'),{CharacterRenderer}=await import(site+'src/CharacterRenderer.js')
 const {extendTurn}=await import('/V44/Site/src/Turn.js')
 const raw=await loadCharacter({full:version===43?true:'turn'})
 if(version===43){
   const file='/V44/Site/assets/turn'
   const turn=await fetch(file+'.gz')
   const bytes=new Uint8Array(await new Response(turn.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
   extendTurn(raw,bytes,await (await fetch(file+'.json')).json())
 }
 const k=new CharacterRenderer(document.createElement('canvas'),{capture:true})
 await k.attach(raw,new URL(site+'assets/',location.href),new AbortController().signal,mode==='HD'?'high':'normal')
 const on=mode!=='OFF'
 Object.assign(k.settings,{sleeve:on,lapel:on,skirt:on,neck:on})
 const update=k.look.update.bind(k.look)
 let v
 k.look.update=(...arg)=>{
    update(...arg)
    const d=k.look.uniforms;d.followXY.value=[v.cx||0,v.cy||0];d.viewEye.value[0]+=v.cx||0;d.viewEye.value[2]+=v.cy||0
 }
 for(v of plans){
   if((mode==='OFF'&&!v.cx&&!['collar','coat'].includes(v.id))||(mode==='HD'&&!['portrait','coat','front','cuff','zoom1065','hairRear','ribbon'].includes(v.id)))continue
   k.size(v.w,v.h);k.settings.light=v.light
   k.render({x:0,y:0,trackRoot:false,...v},k.motion.raw(v.frame))
   if(k.gl.getError())throw Error('GL '+v.id)
   out.frames.push([mode,v.id])
   batch.push([mode,v.id,k.canvas.toDataURL('image/png').split(',')[1]])
   if(batch.length===5)await sendBatch(0)
 }
 if(batch.length)await sendBatch(0)
 out.stats.push(k.stats());k.dispose()
}
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'