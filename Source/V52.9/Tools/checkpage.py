from pathlib import Path
import sys
d=Path(__file__).resolve().parents[1];temp=d/'Temp'
src=(temp/'reviewCheck.html' if 'draft'in sys.argv else next((d/'Delivery').glob('*.html'))).read_text('utf8')
snippet="""<script>
let errs=[];
window.addEventListener("error",e=>errs.push(e.message||"load error"))
async function checkcontrols(){
let wanted=location.hash.slice(1)
let buttons=[...document.querySelectorAll('nav button')]
try{
for(let b of buttons)b.click()
for(let b of document.querySelectorAll('#tracks button')){b.click();for(let f=1;f<=109;f++){let s=document.querySelector('#seek');s.value=f;s.dispatchEvent(new Event('input'))}}
document.querySelector('#bones').click()
for(let b of document.querySelectorAll('#tracks button'))b.click()
for(let n of ['cutFrame','plane','detail','rfPose','overlayPick','poseDir']){
 let a=document.getElementById(n);for(let opt of a.options){a.value=opt.value;a.onchange()}
}
}catch(err){errs.push(err.message)}
if(wanted=='anim'){$('tracks').children[2].click();setF(37)}
if(wanted=='slice'){$('plane').value='X0';$('cutFrame').value='1'}
if(wanted=='screen'){$('overlayPick').value='E2'}
if(wanted=='wear'){$('detail').value='near';$('detail').onchange();$('poseDir').value='right'}
if(wanted=='info'){$('rfPose').value='37'}
if(wanted=='body'){$('tracks').children[3].click();setF(37);wanted='anim'}
buttons[['wear','anim','slice','screen','info'].indexOf(wanted)].click()
let flag=document.createElement('div');flag.style='position:fixed;top:0;right:0;font-size:12px;background:white;color:'+ (errs.length?'red':'green');flag.textContent='QA '+(errs.length?errs.slice(0,3):'OK')+' / '+document.documentElement.scrollWidth+' / '+document.images.length;document.body.appendChild(flag)
}
window.onload=checkcontrols
</script>"""
(temp/'interactive-test.html').write_text(src.replace('</body>',snippet+'</body>'),'utf8')

