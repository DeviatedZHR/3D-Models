from bundle import *
s=(p/'labtt.html').read_text()
ix=s.index('async function go(app,p){')
s=s.replace('46000','120000')
s=s[:ix]+"""async function go(app,p){
const marks=[],gpu=[],heap=[],g=app.k.gl,ext=g.getExtension('EXT_disjoint_timer_query_webgl2'),queue=[]
const now=()=>performance.now(),mem=()=>performance.memory?.usedJSHeapSize||0
const start=now(),stats=app.stats(),first=mem()
let last=start,seen=0
function drain(){
   while(queue.length && g.getQueryParameter(queue[0],g.QUERY_RESULT_AVAILABLE)){
    const q=queue.shift()
    if(!g.getParameter(ext.GPU_DISJOINT_EXT))gpu.push(g.getQueryParameter(q,g.QUERY_RESULT)/1e6)
    g.deleteQuery(q)
   }
}
const fn=app.step.bind(app)
app.step=dt=>{
 const t=now()
 if(marks.length%560===32)app.play('wave')
 if(marks.length%560===200)app.play('bow')
 const q=ext&&g.createQuery()
 if(q)g.beginQuery(ext.TIME_ELAPSED_EXT,q)
 fn(dt)
 if(q){g.endQuery(ext.TIME_ELAPSED_EXT);queue.push(q);drain()}
 marks.push([t-last,now()-t,app.k.cpuMs,app.k.animMs,app.canvas.width,app.canvas.height,app.actor.mood,app.k.bytes])
 last=t
 if(marks.length%60===0)heap.push(mem())
}
const watch=await new Promise(r=>{
 const id=setInterval(()=>{if(marks.length>=4050||now()-start>74000){clearInterval(id);r(now()-start)}},85)
})
const lastStats=app.stats(),end=mem()
const info=app.k.renderer.info
app.dispose()
document.body.textContent='RESULT'+JSON.stringify({stats,lastStats,heap,first,end,marks,gpu,watch,disposal:info.memory,version:navigator.userAgent})+'ENDRESULT'
}
</script></body></html>"""
(p/'longrun.html').write_text(s,'utf-8')

