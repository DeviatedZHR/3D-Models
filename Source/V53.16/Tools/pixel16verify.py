from pathlib import Path
import sys,numpy as np,json,hashlib
sys.path.insert(0,str(Path(__file__).parent))
from b16 import get16,p16,k,geom,coords,C,B,hits,tree,selfcheck
import pixel16fit
R=Path(__file__).resolve().parents[1]
s,o,_=get16('D1')
sha=hashlib.sha256(p16.read_bytes()).hexdigest()
wasfit=bool(o['Facing'].data.attributes['mix5311'].data[178].value>.98)
if not wasfit:pixel16fit.apply(s,o)
rows=[]
for j in range(172):
 s.frame_set(j);dg=C.evaluated_depsgraph_get()
 p,t=geom(o['Facing'],dg);tb=tree(p,t)
 k0=['Dress','0972','0940','0937','0938','0939','0943']
 data={name:len(hits(tb,tree(*geom(o[name],dg)))) for name in k0}
 data['self']=len(selfcheck(tb,t))
 data['frame']=j
 if any(data[v]for v in k0+['self']):print('warn',data,flush=True)
 if j%50==0:print('frame',j,flush=True)
 rows.append(data)
file='pixel16verify' if wasfit else 'pixel16trialverify'
(R/'Audit'/(file+'.json')).write_text(json.dumps(dict(sha256=sha,applied_in_memory=not wasfit,rows=rows),indent=1),'utf8')
print('end',wasfit,file,flush=True)

