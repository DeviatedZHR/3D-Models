// Separate pass for the 673 unchanged V44 samples, rendered by the V46 showcase code.
async function go(lab){
 const {CharacterRenderer}=await import('./src/CharacterRenderer.js')
 const {loadCharacter}=await import('./src/CharacterLoader.js')
 const canvas=lab.canvas
 lab.dispose()
 const base=new URL('./assets/',location.href)
 const ctl=new AbortController(),k=new CharacterRenderer(canvas,{aa:true})
 await k.attach(await loadCharacter({base,full:'turn',signal:ctl.signal}),base,ctl.signal,'normal')
 k.size(987,697)
 const gl=k.gl,ext=gl.getExtension('EXT_disjoint_timer_query_webgl2')
 const raf=()=>new Promise(resolve=>requestAnimationFrame(resolve))
 const out={tests:[],error:[],agent:navigator.userAgent,seq:[],stats:k.stats(),dim:[canvas.width,canvas.height],ext:!!ext}
 const view={x:0,y:0,yaw:0,pitch:.025,z:.83,span:2.03,trackRoot:true}
 const draw=f=>k.render(view,k.motion.raw(f))
 for(const [id,lo,hi]of [['main',701,1276],['turn',1301,1397]]){
   const r={id,split:'legacy',mode:'V44',frames:hi-lo+1,samples:[],gpu:[],disjoint:0}
   const pending=[]
   function poll(){
     if(!ext)return
     if(gl.getParameter(ext.GPU_DISJOINT_EXT)){r.disjoint++;while(pending.length)gl.deleteQuery(pending.shift());return}
     while(pending.length&&gl.getQueryParameter(pending[0],gl.QUERY_RESULT_AVAILABLE)){
       const q=pending.shift()
       r.gpu.push(gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6);gl.deleteQuery(q)
     }
   }
   for(let j=0;j<12;j++){await raf();draw(lo+j)}
   await raf()
   for(let j=lo;j<=hi;j++){
     const t=performance.now()
     poll()
     const q=ext&&gl.createQuery()
     if(q)gl.beginQuery(ext.TIME_ELAPSED_EXT,q)
     draw(j)
     if(q){gl.endQuery(ext.TIME_ELAPSED_EXT);pending.push(q)}
     const cpu=performance.now()-t
     await raf()
     r.samples.push([performance.now()-t,cpu,null,null,null])
   }
   for(let j=0;j<32&&pending.length;j++){await raf();poll()}
   r.gl=gl.getError()
   if(r.gl)out.error.push(id+' gl '+r.gl)
   out.seq.push(r)
 }
 out.last=k.stats()
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
