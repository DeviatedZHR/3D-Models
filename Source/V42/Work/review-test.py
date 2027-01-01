from pathlib import Path
p=Path(__file__).resolve().parent
f=next(p.parent.glob('*网页迁移验收.html'))
s=f.read_text('utf8')
a="""<script>
let finished=false
const tick=performance.now()
window.hold=function(){
 if(!finished&&performance.now()-tick<30000){let el=document.createElement('script');el.src='hold.js';el.onload=()=>el.remove();document.head.append(el)}
}
hold()
async function startCheck(){
 for(const t of ['tri','maps']){
  const pick=document.querySelector('#'+t+' select')
  for(let i=0;i<pick.length;i++){pick.selectedIndex=i;pick.onchange()
   await Promise.all([...document.querySelectorAll('#'+t+' img')].map(i=>i.decode()))
  }
  pick.selectedIndex=t==='tri'?5:9;pick.onchange()
 }
 for(const img of document.querySelectorAll('img[data-key]')){img.loading='eager';await img.decode()}
 document.querySelector('#three').scrollIntoView()
 setTimeout(()=>{finished=true},720)
}
startCheck().catch(e=>{document.body.textContent='FAIL '+e;finished=true})
</script>"""
(p/'hold.js').write_text('hold()')
(p/'reviewtest.html').write_text(s.replace('</html>',a+'</html>'),'utf8')
