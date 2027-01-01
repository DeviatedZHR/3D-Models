from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.5/Tools'))
from hit535 import tree,hits,selfcheck
import time,numpy as np
P=Path(__file__).resolve().parents[1]/'Temp'
d=dict(np.load(P/'shortD.npz'))
names=['0972','Dress','0940'];n=d['0973'].shape[1];F=d['0973F']
refs=[[tree(v,d[name+'F'])for v in d[name]]for name in names]
def check(dp):
 res=[]
 for i,v in enumerate(d['0973']):
  p=v+dp[i]
  t=tree(p,F);h=selfcheck(t,F)
  if len(h):res.extend(np.column_stack([np.full(len(h),i),np.zeros(len(h)),F[h[:,0]],F[h[:,1]]]))
  for j,m in enumerate(names):
   h=hits(t,refs[j][i])
   if len(h):res.extend(np.column_stack([np.full(len(h),i),np.full(len(h),j+1),F[h[:,0]],d[m+'F'][h[:,1]]]))
 return np.array(res,dtype='i').reshape(-1,8)
start=time.monotonic();print('ready',flush=True)
while time.monotonic()-start<480:
 r=P/'shortReq.npy'
 if not r.exists():
  time.sleep(.03);continue
 dp=np.load(r);r.unlink()
 if dp.size<2:break
 y=check(dp);print(len(y),flush=True)
 np.save(P/'shortTmp.npy',y);(P/'shortTmp.npy').replace(P/'shortAns.npy');start=time.monotonic()
