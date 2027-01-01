window.keep=()=>{const t=document.createElement('script');t.src='../Work/gate.js';t.onload=()=>t.remove();document.head.append(t)}
const tick0=performance.now()
window.fail=err=>{document.body.textContent='ERROR '+err;window.finished=true}
window.onerror=(m,u,l,c,e)=>fail([m,u,l,c,e?.stack].join(' '))
window.addEventListener('unhandledrejection',e=>fail(e.reason?.stack||e.reason))
keep()
window.addEventListener('keystoneready',async()=>{
 try{
  const app=window.character,p=document.querySelector('#buddy')
  await go(app,p)
  window.finished=true
 }catch(e){fail(e.stack||e)}
})
