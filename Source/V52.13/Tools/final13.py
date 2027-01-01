"""Read back the actual files and cross-check the linked audit sources."""
from pathlib import Path
import json,hashlib,base64,re
r=Path(__file__).resolve().parents[1];D=r/'Delivery'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((r/'Audit'/(n+'.json')).read_bytes())
b=next((r/'Blender').glob('*.blend'))
a=load('check13');x=digest(b);assert x==a['sha256']==load('contacts')['sha256']==load('fullhits')['source_sha256']==load('links13')['source']==load('quality13')['source']==load('waist13')['source']
assert digest(next((r.parent/'V52.12/Blender').glob('V52.12-*.blend')))==a['source_sha256']
assert x==json.loads((r/'Mapping/handoff.json').read_bytes())['blend']
for k in ('T1','U1'):
 assert not a['scenes'][k]['inspection']['invalid_drivers'] and max(a['scenes'][k]['gap_mm'])==0
 assert load('film13')['models'][k]['source']['matched_all_frames']
p=next(D.glob('*.html'));s=p.read_bytes(); assert digest(p)==load('viewer')['sha256']
assert digest(next(D.glob('*.mp4')))==load('video')['sha256']
assert digest(next(D.glob('*.png')))==digest(r/'Temp/sheet.png')
d=json.loads(s.split(b'const img=',1)[1].split(b',doc=',1)[0])
assert len(d)==load('viewer')['images']
n=0
for file in (r/'Review').glob('*/*.webp'):
 if file.stem not in d:continue
 assert base64.b64decode(d[file.stem].split(',')[1])==file.read_bytes(),file
 n+=1
assert n==len(d)
assert len(list((r/'Review/Studio').glob('U1-*.webp')))==46
proof=dict(source=x,images_verified=n,html=digest(p),motion=load('video')['sha256'],poster=digest(next(D.glob('*.png'))),matched_source=True,full_frames=True,view_sections=7)
(r/'Audit/final13.json').write_text(json.dumps(proof,indent=1),'utf8')
print(proof)

