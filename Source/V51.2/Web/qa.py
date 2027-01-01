from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1];T=D/'Temp';html=(D/'Delivery/基石少女-V51.2-八向灰模与试衣对照.html').read_text('utf8')
def gen(k,s):
 (T/(k+'.html')).write_text(html.replace('wipe(50);render();', 'wipe(50);'+s),'utf8')
gen('desk','render();')
gen('narrow',"""$('measure').checked=true;$('outline').checked=true;zone='waist';layer='form';render();""")
(T/'phone.html').write_text('<!doctype html><body style="margin:0"><iframe style="border:0" width="390" height="1025" src="narrow.html"></iframe></body>','utf8')
gen('split',"""$('measure').checked=true;$('outline').checked=true;zone='waist';layer='coat';angle=35;choose('D1','E2');""")
gen('test',"""(async()=>{
 const assert=(n,m)=>{if(!n)throw Error(m)};
 let tests=0;
 for(const k of ['coat','form','inner']){
  layer=k;
  for(let j=0;j<8;j++){
   angle=angles[j];zone=views[(j+1)%4][0];$('outline').checked=j%2===0;$('measure').checked=j%3===0;
   await render();assert($('grid').childElementCount===6,'cards');
   for(let canvas of $('grid').querySelectorAll('canvas')){
    assert(canvas.width===900 && canvas.getAttribute('aria-label').includes(labels[j]),k+j);
    tests++;
   }
  }
 }
 $('refs').checked=false;await change('form');assert($('grid').childElementCount===4,'4-up');
 assert(getComputedStyle($('lc')).backgroundColor==='rgb(255, 255, 255)','opaque slider');await choose('M','E3');wipe(25);assert($('lc').style.clipPath.includes('75%'),'wipe');
 $('flash').click();assert($('wipe').value=='100','flash');
 $('reset').click();assert($('wipe').value=='50','reset');
 $('swap').click();await render();assert(L==='E3'&&R==='M','swap');
 await choose('D1','E2');await step(1);assert(angle===0,'cycle');
 assert($('numbers').children.length===6,'table');
 document.body.textContent='PASS '+tests+' panels, 24 angle/layer combinations, guide, ghost, select, split, swap, flash, reset, angle loop';
})().catch(e=>document.body.textContent='FAIL '+e.stack)""")

