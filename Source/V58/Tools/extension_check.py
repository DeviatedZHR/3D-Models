"""Isolate T1's cloth length constraint in memory. Never save modified scene."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode=='read'
import numpy as np
src=hashlib.sha256(path.read_bytes()).hexdigest()
j=json.loads((base/'Audit/check-final.json').read_bytes())
assert j['sha256']==src
r={x['f']:x['span_mm'] for x in j['frames']}
ctrl=obj('0940').modifiers['T1 · 腋下布长约束']
assert ctrl.show_viewport and ctrl.show_render
edges=[('0940',54,953),('0943',98,99),('0940',133,139)]
def measure(orig=False):
 out={}
 for name,i,k in edges:
  o=obj(name) if orig else evaluate(obj(name))
  a,b=[o.matrix_world@o.data.vertices[z].co for z in (i,k)]
  out[f'{name}/{i}-{k}']=round(1000*(a-b).length,5)
 return out
s.frame_set(3930);update()
raw=measure()
is_edge={f'{k}/{i}-{t}':any(set(e.vertices)=={i,t} for e in evaluate(obj(k)).data.edges) for k,i,t in edges}
block=[(3930,4014),(4279,4321)]
after={}
for a,b in block:
 for f in {a,b,*(max(range(a,b+1), key=lambda i:r[i][k]) for k in raw)}:
  s.frame_set(f);update()
  after[f]=measure()
  assert all(abs(after[f][k]-r[f][k])<.003 for k in raw)
ctrl.show_viewport=False;update()
before={};out={}
for a,b in block:
 rr=range(a,b+1)
 for f in rr:
  s.frame_set(f);update()
  before[f]=measure()
 d=out[str(a)]={}
 for k in raw:
  i=max(rr,key=lambda f:before[f][k]);t=max(rr,key=lambda f:r[f][k])
  d[k]=dict(off_peak=[i,before[i][k]],on_peak=[t,r[t][k]],peak_reduction_percent=round(100*(1-r[t][k]/before[i][k]),3))
ctrl.show_viewport=True;update()
print(out,flush=True)
(base/'Audit/lengths.json').write_text(json.dumps(dict(source=src,control=ctrl.name,unit='mm',evaluated_at_3930=raw,edge=is_edge,clips=out,off=before,verified=after),ensure_ascii=False,indent=1),'utf8')
