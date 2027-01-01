from bundle import *
s=(p/'labtt.html').read_text()
ix=s.index('async function go(app,p){')
s=s[:ix]+"""async function go(app,p){
const k=app.k,g=k.gl,pixel=new Uint8Array(4)
const v={x:0,y:0,yaw:0,pitch:.025,z:.865,span:1.9}
const sync=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel)
k.size(768,930);k.render(v,k.motion.raw(719));sync()
const now=()=>performance.now(),firstPaint=now(),marks=[],heap=()=>performance.memory?.usedJSHeapSize,heapStart=heap()
for(let i=0;i<340;i++){
 const start=now()
 k.render(v,k.motion.raw(719+(i+155)%165))
 const done=now()
 sync()
 if(i>=10)marks.push([now()-start,k.animMs,done-start])
}
const stats=app.stats(),after=heap(),control=app.k.renderer.info
app.dispose()
document.body.textContent='RESULT'+JSON.stringify({stats,flags:g.getError(),heapStart,after,marks,firstPaint,disposed:control.memory})+'ENDRESULT'
}
</script></body></html>"""
(p/'cmatch.html').write_text(s,'utf-8')
