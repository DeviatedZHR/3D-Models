from bundle import *
f=(p/'labtt.html').read_text().split('async function go(app,p){')[0]
(p/'fulltt.html').write_text(f+"""async function go(app,p){
const tests=[],error=[],meta=app.k.data.metadata,peaks=[],root=[],b=app.k.renderer.info
const check=(s,v,q)=>{tests.push([s,v,q]);if(!v)error.push(s)}
check('full',app.frame===701&&meta.end===1276,app.frame)
document.querySelector('#run').click()
app.step(1/24)
check('one tick',app.frame===702,app.frame)
document.querySelector('#run').click()
let diff=0,maxdist=0
for(let f=701;f<=1276;f++){
 app.sample(f);app.step(1/24)
 const M=app.pose.skin,s=app.k.look.uniforms.followXY.value
 root.push([M[12],M[13]]);diff=Math.max(diff,Math.hypot(s[0]-M[12],s[1]-M[13]))
 if(app.k.gl.getError())error.push('GL '+f)
 if(f%24===4||f===1276){
  const g=app.k.gl,w=g.drawingBufferWidth,h=g.drawingBufferHeight
  const px=new Uint8Array(w*h*4);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,px)
  let a=0;for(let j=3;j<px.length;j+=4*17)if(px[j]>100)a++
  peaks.push(a)
 }
}
const d=Math.hypot(root[0][0]-root.at(-1)[0],root[0][1]-root.at(-1)[1])
check('net travel',Math.abs(d-5.51)<.003,d)
check('view follows XY',diff<.00001,diff);check('sample coverage',Math.min(...peaks)>100,peaks)
check('end',app.frame===1276)
const stats=app.stats()
app.dispose()
document.body.textContent='RESULT'+JSON.stringify({tests,error,stats})+'ENDRESULT'
}</script></body></html>""","utf8")
