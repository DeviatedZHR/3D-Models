from pathlib import Path
import json,base64,sys,hashlib,os,re
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];A=R/'Audit';U=R/'Temp';T=R/'Tools';S=R/'Delivery'
def load(k):return json.loads((A/(k+'.json')).read_bytes())
img={};b=load('benchmark');f=load('film12');c=load('check12');h=load('fullhits')
assert h['source_sha256']==c['sha256']==hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
assert c['packed'] and not c['shared'] and c['skeleton_frames_equal'] and c['libraries']==0 and h['exact']
for k in ('T1','B3'):
 s=c['scenes'][k];assert not s['inspection']['invalid_drivers'] and not s['inspection']['external_object_links']
 assert max(s['gap_mm'])<.01
for path in sorted((R/'Review').glob('*/*.webp')):
 k=path.stem
 assert k not in img,k
 if path.parent.name=='Film' and not re.match('^(T1|B3|D|X|B3Z|T1Z)-[0-9]+$',k):continue
 with Image.open(path)as im:im.load()
 img[k]='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode()
scale={}
for k in ('T1','B3','D','X'):
 d=np.load(U/(('refs' if k in 'DX'else '')+k+'.npz'));scale[k]=[len(d['part']),len(d['f'])]
 for a in range(0,360,45):
  for m in ['clay','wear']+(['body'] if k not in 'DX' else []):assert f'{k}-{m}{a}' in img
 for n in range(1,171):assert f'{k}-{n}' in img
 if k not in 'DX':
  for n in range(1,171):assert f'{k}Z-{n}' in img
  for n in (140,150,160):
   for a in (65,155):assert f'{k}-hem{n}_{a}' in img
  for key in ('sh','ax','arm','neck','hand','waist','pelvis','hem','leg','knee','boot','pin'):assert f'{k}-wire{key}' in img
  assert c['scenes'][k]['total']['v']==scale[k][0]
  assert f['models'][k]['torso'][36]==load('strain'+k)['torso']['frames']['37'][1]
for k in ('B3','T1'):
 src=json.loads((U/f'film{k}.source.json').read_bytes())
 assert src['matched_all_frames']
 src['blend']='Blender/'+c['target']
 f['models'][k]['source']=src
assert not c['materials']['unresolved_drivers']
(A/'film12.json').write_text(json.dumps(f,ensure_ascii=False),'utf8')
doc=dict(check=c,metric=b['models'],film=f,hit=h,scale=scale)
s=(T/'review12.html').read_text('utf8').replace('/*DATA*/','const img='+json.dumps(img,separators=(',',':'))+',doc='+json.dumps(doc,ensure_ascii=False)+';').replace('/*APP*/',(T/'app12.js').read_text('utf8'))
dest=S/'基石少女-V52.12-全身拓扑与形变对比.html'
with dest.open('w',encoding='utf8',newline='')as fd:fd.write(s);fd.flush();os.fsync(fd.fileno())
(A/'viewer.json').write_text(json.dumps(dict(images=len(img),size=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),scale=scale)),'utf8')
print('ok',len(img),dest.stat().st_size)
if 'test'in sys.argv:
 code="""try{
 let missing=0
 const ck=()=>{if(document.querySelector('main').innerText.includes('undefined'))throw Error('undefined');if([...document.querySelectorAll('main img')].some(x=>!x.src.startsWith('data:image/webp')))missing++}
 for(page=0;page<=5;page++){draw();ck()}
 for(wire of Object.keys(spots)){page=1;draw();ck()}
 for(sub of Object.keys(grp)){page=2;draw();ck()}
 page=3;zoom=true;draw();fp=160;setFilm();ck()
 page=Number(location.hash.slice(1))||0;angle=0;wire='sh';sub='detail';frame=37;draw()
 document.body.dataset.test=missing?'failed':'pass'
 document.querySelector('header span').textContent='VERIFY '+(missing?'FAIL':'OK')+'    /    '+Object.keys(img).length
 }catch(e){document.body.innerHTML='<h1>'+e.message+'</h1>'}"""
 (U/'interactive-test.html').write_text(s.replace('</script>',code+'</script>'),'utf8')
