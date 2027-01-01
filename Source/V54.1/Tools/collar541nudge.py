import numpy as np,bpy,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R.parent/'V53.16/Tools'))
import b16
a=dict(np.load(T/'collarraw.npz'));V=np.load(T/'collartrial.npz')['out'][None];V[0,:,:,0]+=np.load(T/'collarchange.npy')
c=dict(np.load(R.parent/'V53.16/Temp/D1_coat.npz'));d=dict(np.load(R.parent/'V53.16/Temp/D1_dress.npz'))
V=np.repeat(V,10,axis=0);V[:,:,129,1]+=np.arange(10)[:,None]
t=a['0937f'];count=np.zeros((len(V),172,5),'i')
for j,i in enumerate(range(172)):
 tr=[b16.tree(u,v if v.ndim==2 else v[i])for u,v in [(a['0972'][i],a['0972f']),(a['Facing'][i],a['Facingf']),(d['p'][i],d['f']),(c['p'][i],c['f'][i])]]

 for m,w in enumerate(V):
  p=w[j];bt=b16.tree(p,t)
  count[m,j]=[len(b16.selfcheck(bt,t)),*[len(b16.hits(bt,x))for x in tr]]
  if m in (5,7) and np.any(count[m,j]):print(i,m,count[m,j],t[np.array(b16.hits(bt,tr[-1]),dtype='i').reshape(-1,2)[:,0]])
print('best',[(i,count[i].sum(0).tolist())for i in np.argsort(count.sum((1,2)))[:20]])
np.save(T/'collarnudge.npy',count)
