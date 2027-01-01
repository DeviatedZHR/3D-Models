async function go(app,pet){
const scenes=pet?['pet']:['full','half','face'],out={start:performance.now(),stats:app.stats(),seq:[],agent:navigator.userAgent}
app.perf.dpr=()=>1
const gl=app.k.gl, ext=gl.getExtension('EXT_disjoint_timer_query_webgl2')
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const tick=app.step.bind(app)
let tag,prev=0
app.step=dt=>{
 if(!tag)return tick(dt)
 const t=performance.now(),q=ext&&gl.createQuery()
 if(q)gl.beginQuery(ext.TIME_ELAPSED_EXT,q)
 tick(dt)
 if(q){gl.endQuery(ext.TIME_ELAPSED_EXT);tag.q.push(q)}
 const v=performance.now()
 if(prev)tag.samples.push([t-prev,v-t,app.k.animMs,app.canvas.width,app.canvas.height,app.k.renderer.info.render.calls,app.actor.mood])
 prev=t
 if(ext)while(tag.q.length&&gl.getQueryParameter(tag.q[0],gl.QUERY_RESULT_AVAILABLE)){
  const u=tag.q.shift();if(!gl.getParameter(ext.GPU_DISJOINT_EXT))tag.gpu.push(gl.getQueryParameter(u,gl.QUERY_RESULT)/1e6)
  gl.deleteQuery(u)
 }
}
for(const mode of scenes){
 app.setView(mode);app.lookAt(null);await sleep(1350)
 const start=performance.now();tag={mode,samples:[],gpu:[],q:[]};prev=0
 for(let it=0;it<2;it++){
   app.play('wave');await sleep(3500)
   app.play('bow');await sleep(4900)
   await sleep(2100)
 }
 const r=tag;tag=null
 r.ms=performance.now()-start;r.heap=performance.memory?.usedJSHeapSize
 for(const u of r.q)gl.deleteQuery(u);delete r.q
 out.seq.push(r)
}
out.end=performance.now();out.last=app.stats();out.err=gl.getError();const info=app.k.renderer.info
app.dispose();out.disposed=info.memory
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
