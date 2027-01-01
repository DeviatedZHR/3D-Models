// Real-time playback: interpolate source-time at every RAF until the last sample.
// The lab UI deliberately keeps a rolling 240-sample window. This captures all timers.
async function go(lab){
 const gl=lab.k.gl,ext=lab.timer
 const raf=()=>new Promise(resolve=>requestAnimationFrame(resolve))
 const out={stats:lab.stats(),tests:[],error:[],agent:navigator.userAgent,seq:[],timing:'24 fps fractional playback; rAF, no manual skipping'}
 out.ext=!!ext;out.dim=[lab.canvas.width,lab.canvas.height]
 out.capture=gl.getContextAttributes().preserveDrawingBuffer
 let current=null
 lab.gpu.push=function(t){if(current)current.gpu.push(t);return Array.prototype.push.call(this,t)}
 for(const clip of lab.clips){
   if(!clip.parts.includes('collision'))continue
   const t0=performance.now()
   await lab.select(clip.id,0)
   const r={id:clip.id,split:clip.split,mode:'live',frames:clip.frames,switchMs:performance.now()-t0,samples:[],gpu:[],disjoint:0}
   lab.mode('auto')
   for(let j=0;j<12;j++){await raf();lab.seek(j%clip.frames)}
   lab.seek(0);lab.resetStats();current=r
   const start=performance.now()
   let prev=start
   do{
     await raf()
     const now=performance.now()
     lab.step((now-prev)*.001)
     r.samples.push([now-prev,lab.cpuMs,lab.layers.cost.pose,lab.layers.cost.collision,lab.layerBytes,lab.frame])
     prev=now
   }while(lab.frame<clip.frames-1)
   if(ext){
     for(let j=0;j<32&&lab.pending.length;j++){
       await raf()
       if(gl.getParameter(ext.GPU_DISJOINT_EXT)){r.disjoint++;break}
       while(lab.pending.length&&gl.getQueryParameter(lab.pending[0],gl.QUERY_RESULT_AVAILABLE)){
         const q=lab.pending.shift();r.gpu.push(gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6);gl.deleteQuery(q)
       }
     }
   }
   r.gl=gl.getError();current=null
   if(r.gl)out.error.push(clip.id+' gl '+r.gl)
   out.seq.push(r)
 }
 out.last=lab.stats()
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
