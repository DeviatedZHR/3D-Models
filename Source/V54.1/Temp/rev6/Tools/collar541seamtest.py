from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import seam541
s,o=load541('B1',out)
def check(f):
 s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
 a=b16.parts(o,dg,['0943','0940','Dress','0972','0937'])
 tr={k:b16.tree(*x)for k,x in a.items()};out=[]
 for n in ('0943','0940'):
  p,t=a[n];z=b16.selfcheck(tr[n],t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  out.append(len(z))
  out.extend(len(b16.hits(tr[n],tr[m])) for m in (['Dress','0972']if n=='0943'else ['Dress','0972','0937']))
 return out
for k,r in [(0.8,25),(.58,25),(.38,25),(.25,25),(1,25)]:
 seam541.apply(s,o,k,r);C.view_layer.update()
 print(k,r,[check(f)for f in (27,28,30,37)],flush=True)
