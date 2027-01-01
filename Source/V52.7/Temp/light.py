from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from rig import *
from sculpt import tree,measure
load(dst if not args else D/'Temp'/(args[0]+'.blend'))
for sc in B.scenes:
 k=sc['trial']
 if k[:2] not in ['RQ','RR']:continue
 C.window.scene=sc;C.view_layer.update()
 m,s,a=[tree(piece(sc,q)) for q in ['Metal','Seat','0937']]
 data=[]
 for x in np.arange(-32,32.1,.5):
  for z in np.arange(1316.,1330.,.25):
   ys=measure(s,x,z)
   if not ys:continue
   ym=measure(m,x,z);ya=measure(a,x,z)
   if ys>=ym-.1:data.append((ys-ym,x,z,ys,ym,ya))
 if data: print(k,len(data),np.array(data).min(0).round(1),np.array(data).max(0).round(1),np.array(max(data)).round(1))
 else:print(k,'clear')
