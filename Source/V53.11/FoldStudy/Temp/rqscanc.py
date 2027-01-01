from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
s,o,src=get5311('Y3')
import hip, rear, restback, tension
hip.apply(s,o,src)
rear.apply(s,o,src)
restback.apply(s,o,src)
tension.apply(s,o,src)
for f in list(range(140,172))+[0,50,120]:
 activate(s,f);dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,"0610 0727 Dress 0940 0972 0973".split())
 T={n:tree(v,t)for n,(v,t)in obj.items()}
 def scan(n):
  out=[]
  v,t=obj[n]
  for h in range(0,32):
   htr=tree(v+[0,h,0],t)
   if all(not len(hits(htr,T[m])) for m in ('Dress','0972','0973')):
    if not out:out.append(h)
    if not len(hits(htr,T['0940'])):out.append(h);break
  return out
 val=[g.nodes.get('Value').outputs[0].default_value for g in B.node_groups if '后幅与羽饰联动'in g.name]
 print(f,[round(v,3)for v in val],scan('0610'),scan('0727'),flush=True)
