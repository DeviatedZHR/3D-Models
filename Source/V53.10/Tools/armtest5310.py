"""Test the upper-arm adjustment on an independent in-memory copy.
    blender -b --factory-startup --disable-autoexec -P Tools/armtest5310.py -- [all]
Only writes Temp/armtest_final.json, no edits to .blend.
"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5310 import *
import arm5310
sc,oo,src=begin(p10,'X1')
g=oo['0972']
for mo in g.modifiers:
 if mo.type=='MASK':mo.show_viewport=False
arm5310.apply(sc,oo,src)
report=[]
ids0=list(arm5310.WEIGHTS)
selected=list(range(172)) if 'all' in sys.argv else [0,1,13,25,37,85,120,130,140,150,160,163,171]
for f in selected:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 obj=parts(oo,dg,std+['0972','0958','0954','0000'])
 errs,trees,log=checks(obj,True)
 p,t=obj['0972'];b=selfcheck(trees['0972'],t)
 if len(b):b=b[np.isin(t[b],ids0).any((1,2))]
 if len(b):log.append(['skin-self',len(b),t[b][:1].tolist()])
 if log:report.append((f,log))
print('frames',len(selected),'hit_frames',len(report),report[:4],flush=True)
(U10/'armtest_final.json').write_text(json.dumps(dict(frames=selected,issues=report),ensure_ascii=False),'utf8')
