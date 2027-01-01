"""Deliver a self-contained project proof with original Blender plates, no rendering library required."""
from pathlib import Path
from PIL import Image
import sys,json,base64,hashlib
D=Path(__file__).resolve().parents[1]
R=D/'Review';A=D/'Audit';T=D/'Temp';public=D/'Delivery'
test='test' in sys.argv
def url(f):return 'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode()
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
imgs={};qa={}
for n,c in [('form',4),('coat',6)]:
 for a in [0,35,90,135,180,-135,-90,-35]:
  f=R/(n+'-'+str(a)+'.webp')
  im=Image.open(f);assert im.size==(816*c,1116) and im.mode=='RGBA'
  im.load()
  if not test:assert digest(f)!=digest(T/'Trial01'/'Review'/f.name)
  qa[f.name]={'sha256':digest(f),'cells':c}
  imgs[f.stem]=url(f)
h=(D/'Tools/review-template.html').read_text('utf8').replace('__IMAGES__',json.dumps(imgs,separators=(',',':'))).replace('__METRICS__',(A/'dimensions.json').read_text('utf8'))
if not test:
 (A/'plates.json').write_text(json.dumps(qa,indent=1),encoding='utf8')
 (public/'基石少女-V51-八向体型对照.html').write_text(h,encoding='utf8')
(T/'review.html').write_text(h,encoding='utf8')
# Only local test copies execute the smoke-test controller.
script="""<script>
async function smoke(){
let status=[];
const press=(name,key)=>document.querySelector('#'+name+' [data-key="'+key+'"]').click();
try{
 for(const typ of ['form','coat']){
  press('tabs',typ);
  for(const [a]of vistas){
   press('angles',a);
   let imgs=[...document.querySelectorAll('#stage img')];
   if(imgs.length!==entries(typ).length||!imgs.every(im=>im.src===pictures[typ+'-'+a]))throw Error('Missing panel');
   if(document.documentElement.scrollWidth>window.innerWidth)throw Error('Overflow '+typ)
   status.push(typ+'-'+a)
  }
 }
 press('tabs','slide');press('fabric','form');press('angles',90);press('zoom','torso');
 $('left').value='A';$('left').dispatchEvent(new Event('change'));$('right').value='C';$('right').dispatchEvent(new Event('change'));
 $('switch').click();$('slider').value='41';$('slider').dispatchEvent(new Event('input'));
 if(left!=='C'||right!=='A'||pos!==41||angle!==90||zoom!=='torso')throw Error('Invalid comparison');
 press('fabric','coat');$('left').value='D';$('left').dispatchEvent(new Event('change'));$('right').value='X';$('right').dispatchEvent(new Event('change'));
 if($('split').querySelectorAll('img').length!==2||left!=='D'||right!=='X')throw Error('References');
 if(![...$('split').querySelectorAll('img')].every(im=>im.src===pictures['coat-90']))throw Error('Missing slider')
 if(document.documentElement.scrollWidth>window.innerWidth)throw Error('Overflow');
 document.documentElement.dataset.result='PASS-'+status.length
}catch(e){document.documentElement.dataset.result='FAIL-'+e.message}
}
if(location.hash==='#test'){smoke()}
else if(location.hash==='#coat'){setMode('coat');angle=35;paint()}
else if(location.hash==='#mobile'){setMode('form');angle=0;paint()}
else{setMode('slide');angle=90;zoom='torso';pos=44;paint()}
</script>"""
(T/'qa.html').write_text(h.replace('</body>',script+'</body>'),encoding='utf8')
print('Offline review assembled',len(h))
