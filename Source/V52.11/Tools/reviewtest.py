"""Offline browser control smoke test in a separate harness. No external assets."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1];T=D/'Temp'
source=next((D/'Delivery').glob('*.html')) if 'final' in sys.argv else T/'preview.html'
text=source.read_text('utf8').replace('</script>',"""
const faults=[];window.onerror=(m,_,l)=>faults.push(m+' '+l)
window.onload=()=>{
try{
const tab=location.hash.slice(1)
if(tab==='check'){
 const old=draw;let n=0
 for(let k=0;k<8;k++){
  for(let g of ['five','two','ref','cand','all']){
   s.tab=k;s.group=g;s.bone=true;s.pair='X'
   const test=()=>{let t=pages[k]();if(t.includes('NaN')||t.includes('undefined'))throw Error('text '+k);n++}
   if(k<2)for(let a=0;a<360;a+=45)for(const m of ['body','clay','wear']){s.angle=a;s.mode=m;test()}
   if(k===2)for(const m of ['chest','seat','hem','ring','waist']){s.part=m;test()}
   if(k===3)for(let f=1;f<171;f+=13){s.f=f;test()}
   if(k===4||k===7)for(let f of Object.keys(poses))for(let m of ['pose','side','front','detail']){
    s.pose=+f;s.motion=m;if(m!='detail'||[1,13,37,85].includes(+f))test()
   }
   if(k===5)for(const m of Object.keys(zones)){s.wire=m;test()}
   if(k===6)for(const m of ['match','crown','macro','r45','r90']){s.pin=m;test()}
  }
 }
 s.tab=7;s.pose=160;draw();document.title='N '+n
}else{
 s.tab=+tab
 if(s.tab===1)s.group='ref'
 if(s.tab===2){s.against='B1';s.pick='B3'}
 if(s.tab===3){s.group='cand';s.f=37}
 if(s.tab===4)s.pose=160
 if(s.tab===5){s.wire='ax';s.group='two';s.pair='D'}
 draw();if(s.tab===3)seek(160)
}
}catch(e){faults.push(String(e))}
setTimeout(()=>{let b=document.createElement('div');let broken=[...document.querySelectorAll('#page img')].filter(x=>x.naturalWidth<2);b.textContent='QA '+(faults.join(' ')||'OK')+' / bad '+broken.length+' / '+document.documentElement.scrollWidth;b.style='position:fixed;right:0;top:0;z-index:8;color:green;background:white';document.body.appendChild(b)},650)}
</script>""")
(T/'interactive-test.html').write_text(text,'utf8')
