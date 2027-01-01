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

seam541.apply(s,o)
C.view_layer.update()
test={};bad={}
for f in dict.fromkeys([26,27,28,29,30,44,45,46,47,48,37,*np.arange(23,33.1,.125),*np.arange(41,51.1,.125)]):
 t=check(f);test[float(f)]=t
 if sum(t):bad[float(f)]=t;print('issue',f,t,flush=True)
 if len(test)%10==0: print('progress',len(test),f,len(bad),flush=True)
(ROOT541/'Audit/collarSeamTest.json').write_text(json.dumps(dict(scope='isolated .58 V54.1 0940 flow easing over B1; [0943 self,Dress,0972,0940 self,Dress,0972,0937]',frames=test,issues=bad),indent=1),'utf8')

