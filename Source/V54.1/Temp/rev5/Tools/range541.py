from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import *
from base541 import ROOT541,out,load541,src
home=ROOT541;temp=home/'Temp';audit=home/'Audit';review=home/'Review'
p16=out
def get16(tag='B1',source=False):
 s,o=load541(tag,out)
 return s,o,srcarm(s)

label='B1'
s,o,src=get16()
shard=int(sys.argv[-2]);count=int(sys.argv[-1])
issues=[]
for ij in range(shard,1369,count):
 f=ij/8;s.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 q={}
 for n in ('0943','0938','0939','0955','0956'):
  p,t=geom(o[n],dg)
  if n in ('0955','0956'):
   lo,hi=(0,453) if n=='0955' else (238,695)
   t=t[(t.min(1)>=lo)&(t.max(1)<hi)]
  b=tree(p,t);z=selfcheck(b,t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[n+'_self']=len(z)

 if any(q.values()):issues.append([f,q])
 if ij%48==0:print(f,len(issues),issues[-1:],flush=True)
print(len(issues),issues[:3])
(audit/'range541.json').write_text(json.dumps(issues))

