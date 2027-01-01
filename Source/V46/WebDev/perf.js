// One fresh RAF callback per source frame. Do not cap dt, drop frames, or time the network as animation.
// GPU timers remain asynchronous, all queried draws explicitly drained after each take.
async function go(lab){
 const out={stats:lab.stats(),tests:[],error:[],agent:navigator.userAgent,seq:[],timing:'performance.now milliseconds, requestAnimationFrame'}
 const gl=lab.k.gl,ext=lab.timer
 const raf=()=>new Promise(resolve=>requestAnimationFrame(resolve))
 out.ext=!!ext;out.dim=[lab.canvas.width,lab.canvas.height]
 out.capture=gl.getContextAttributes().preserveDrawingBuffer
 const body=lab.k.support,show=body.show.bind(body)
 let parity=0
 for(const clip of lab.clips){
   if(!clip.parts.includes('collision'))continue
   const start=performance.now()
   await lab.select(clip.id,0)
   const switchMs=performance.now()-start
   for(const mode of ((parity++)%2===0?['v45','auto','control','raw']:['raw','control','auto','v45'])){
     if(mode==='v45'&&!lab.take.reference)continue
     // Cost isolation only, never part of the clothing quality or action results.
     body.show=mode==='control'?()=>show(false):show
     lab.mode(mode==='control'?'auto':mode)
     const {calls,triangles,support}=lab.stats()
     const r={id:clip.id,split:clip.split,mode,calls,triangles,support,frames:clip.frames,switchMs,samples:[],gpu:[],disjoint:0}
     for(let j=0;j<12;j++){await raf();lab.seek(j%clip.frames)}
     lab.resetStats()
     await raf()
     for(let j=0;j<clip.frames;j++){
       const t=performance.now()
       lab.seek(j)
       await raf()
       r.samples.push([performance.now()-t,lab.cpuMs,lab.layers.cost.pose,lab.layers.cost.collision,lab.layerBytes])
     }
     if(ext){
       for(let j=0;j<32&&lab.pending.length;j++){
         await raf()
         if(gl.getParameter(ext.GPU_DISJOINT_EXT)){r.disjoint++;break}
         while(lab.pending.length&&gl.getQueryParameter(lab.pending[0],gl.QUERY_RESULT_AVAILABLE)){
           const q=lab.pending.shift();lab.gpu.push(gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6);gl.deleteQuery(q)
         }
       }
       r.gpu=lab.gpu.slice()
     }
     r.gl=gl.getError()
     if(r.gl)out.error.push(clip.id+' '+mode+' gl '+r.gl)
     out.seq.push(r)
   }
 }
 out.last=lab.stats()
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
