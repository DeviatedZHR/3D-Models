from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1];T=D/'Temp'
src=(T/'draft.html' if 'draft'in sys.argv else next((D/'Delivery').glob('*.html'))).read_text('utf8')
src=src.replace('</script>',"""
let err=[]
let id=location.hash.slice(1)
window.onerror=m=>err.push(String(m))
function testPage(){
 try{
 if(id==='test'){
 let old=draw;draw=()=>{let q=renderers[s.tab](); if(q.includes('undefined')||q.includes('NaN'))throw Error('invalid text')}
 for(let t=0;t<6;t++){
  s.tab=t;draw()
  for(let group of ['four','all','three','two']){
   s.group=group;s.bone=true;s.pick='A3';s.pair='X'
   if(t===0)for(let m of ['body','clay','wear'])for(let a of angles){s.mode=m;s.a=a;draw()}
   if(t===2)for(let m of Object.keys(zones)){s.wire=m;draw()}
   if(t===3)for(let m of Object.keys(modes))for(let p of Object.keys(poses)){s.motion=m;s.pose=+p;draw()}
   if(t===4)for(let pin of ['match','macro','r90','r45','crown']){s.pin=pin;draw()}
  }
 }
 draw=old;s.tab=5;draw()
 }else if(id==='pose'){s.tab=3;s.motion='front';s.group='three';s.bone=true;draw()}
 else if(id==='ring'){s.tab=4;draw()}
 else if(id==='wire'){s.tab=2;s.wire='ax';draw()}
 else if(id==='rig'){s.tab=1;s.group='three';draw()}
 else if(id==='body'){s.tab=0;s.mode='body';s.a=90;draw()}
 else if(id==='zoom'){document.querySelector('.stage').click()}
 else if(id==='area'){s.tab=3;s.pose=160;draw()}
 }catch(e){err.push(String(e))}
 setTimeout(()=>{let b=document.createElement('div');b.textContent='QA '+(err.length?err.join(' '):'OK')+' / '+document.documentElement.scrollWidth+' / bad '+document.querySelectorAll('#page img').length+'-'+[...document.querySelectorAll('#page img')].filter(im=>im.naturalWidth<3).length;b.style='position:fixed;top:0;right:0;color:green;background:white;z-index:100';document.body.append(b)},600)
}
window.onload=testPage
</script>""")
(T/'interactive-test.html').write_text(src,'utf8')
