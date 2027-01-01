from pathlib import Path
p=Path(__file__).resolve().parent
src=next((p.parents[2]/'Checks').glob('*侧影与举臂复核.html')).read_text('utf8')
for key in ['cut','rig','shape','hook']:
 t="""<script>
 window.onload=()=>{let test=[]
 for (let y of document.querySelectorAll('.controls input')){
 y.click();const visible=[...document.querySelectorAll('[data-g="'+y.name+'"]')].filter(i=>!i.hidden)
 if(!visible.every(i=>i.dataset.i==y.value)||!visible.length)test.push(y.name)
 }
 if("KEY"=="cut")document.querySelector('input[name="cut"][value="0"]').click()
 if("KEY"=="rig"){ document.getElementById('skel').click();document.querySelector('input[name="face"][value="0"]').click()}
 if("KEY"=="shape")document.querySelector('input[name="angle"][value="0"]').click()
 if("KEY"=="hook")document.querySelector('input[name="hw"][value="0"]').click()
 for(let x of document.querySelectorAll('section:not(#KEY),header'))x.hidden=true
 let d=document.createElement('div');d.textContent="Broken images "+[...document.images].filter(i=>i.naturalWidth==0).length+"; selector failures "+test.length+"; document width "+document.documentElement.scrollWidth;document.body.prepend(d)
 }
 </script>"""
 (p/('qa_'+key+'.html')).write_text(src.replace('</body>',t.replace('KEY',key)+'</body>'),'utf8')
