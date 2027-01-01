from pathlib import Path
import sys,time,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from poses13 import *
from b13 import tree,selfcheck,hits
T=Path(__file__).resolve().parents[1]/'Temp'
with np.load(T/'all.npz')as z:
 d=dict(z)
ff=[str(i)for i in range(132,170)]
n=d['names'].tolist();size=d['ix'][7]
def contact(m,dp):
 p=d[m+'p'].copy();p[:size]+=np.einsum('i,ijk->jk',weights(*d[m+'a'][:2]),dp)
 t=[d[m+'t'+k]for k in n]
 b=[tree(p,f)for f in t]
 r=[]
 for j,k in [(0,0),(1,1),(2,2),(0,1),(0,2),(1,2),(0,3),(0,4),(0,6),(0,7),(1,7)]+[(j,8)for j in range(7)]+[(0,9),(0,10)]:
  a=selfcheck(b[j],t[j])if j==k else hits(b[j],b[k])
  if len(a):
   x,y=t[j][a[:,0]],t[k][a[:,1]]
   ok=np.linalg.norm(p[x][:,:,None,:]-p[y][:,None,:,:],axis=3).min((1,2))>.0005
   if ok.any():r.extend(np.column_stack([np.full(sum(ok),int(m)),x[ok],y[ok]]))
 return r
start=time.monotonic()
print('ready',flush=True)
while time.monotonic()-start<550:
 f=T/'req.npy'
 if not f.exists():
  time.sleep(.04);continue
 dp=np.load(f);f.unlink()
 if dp.size==1:break
 if (T/'shorts.npy').exists():
  shorts=np.load(T/'shorts.npy')
  for m in ff:d[m+'p'][size:d['ix'][8]]=shorts[int(m)]
 a=[x for m in ff for x in contact(m,dp)]
 np.save(T/'out.npy',np.array(a,dtype='i').reshape(-1,7));(T/'out.npy').replace(T/'ans.npy')
 print('hits',len(a),flush=True);start=time.monotonic()
