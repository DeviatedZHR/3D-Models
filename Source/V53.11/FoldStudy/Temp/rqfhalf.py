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
sys.path.insert(0,str(FR/'Temp'))
import importlib
importlib.import_module(sys.argv[-1]).apply(s,o,src)
for f in np.arange(140,171,.25):
 if f%1==0:continue
 s.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,"0610 0727 0611 0728 0612 0729 Dress 0940 0972 0973".split())
 T={n:tree(v,t)for n,(v,t)in obj.items()}
 for n,l,r in [('0610','0611','0612'),('0727','0728','0729')]:
  a,b,c,d,e,h=[len(hits(T[n],T[k]))for k in ('0972','0973','Dress','0940',l,r)]
  if a+b+c or not d:print('FLAG',f,n,(a,b,c,d,e,h),flush=True)
  else:print('GOOD',f,n,(d,e,h),flush=True)
