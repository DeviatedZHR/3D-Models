"""Index final pixels from Blender's Save events and cameras evaluated on full replay.
A render_write callback can have stale original-camera data. Never infer frame positions
from an original datablock during the animated render.
"""
from pathlib import Path
import re,json,hashlib,struct
p=Path(__file__).resolve().parents[1]
a=p/'Audit';d=p/'Temp'
def read(f):return json.loads(f.read_bytes())
scan=read(a/'scan-U1.json')
passes=read(a/'passes.json')
assert passes['final']==read(a/'build-U1.json')['sha256']
index={}
for v,log in [('full','body'),('face','portraits')]:
 p0=(d/(log+'.log')).read_text('utf8')
 saved=list(map(int,re.findall("Saved: [^\\n]*?"+v+r"(\d{4})\.png",p0)))
 assert saved==list(range(4350,4878)),(log,len(saved))
 for f in saved:
  second=v=='face' and f in passes['second_pass_face']
  source=passes['final'] if second else passes['initial']
  stem=v+str(f)
  path=d/'frames'/(stem+'.png')
  raw=path.read_bytes()
  assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',raw[16:24])==(720,960)
  digest=hashlib.sha256(raw).hexdigest()
  if second:
   assert read(d/'retake'/(stem+'.json'))['sha']==digest
  index[stem]=dict(i=f-4350,frame=f,name=stem,source=source,sha=digest,camera=scan[str(f)]['cams'][v],verification='reopened and evaluated')
assert len(index)==1056
(a/'frame-index.json').write_text(json.dumps(index,indent=1),'utf8')
print('Confirmed %d frames.'%len(index))
