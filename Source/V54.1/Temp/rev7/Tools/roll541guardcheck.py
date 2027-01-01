from pathlib import Path
import sys,numpy as np,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.16/Tools'));import b16
a=dict(np.load(T/'collarraw.npz'))
c=np.load(T/'B1_coat.npz');d=np.load(T/'B1_dress.npz')
V=np.load(T/'rollcandidate.npy',mmap_mode='r')
t=a['0937f'];count=np.zeros((len(V),172,5),'i')
labels=range(len(V))if 'all'in sys.argv else list(map(int,sys.argv[sys.argv.index('--')+1:]))
for i in (range(172) if 'all'not in sys.argv else (171,37,28,125,126,127,128,129,130,131,132,133,149,150,160,0,76,14)):
 tr=[b16.tree(u,v if v.ndim==2 else v[i])for u,v in [(a['0972'][i],a['0972f']),(a['Facing'][i],a['Facingf']),(d['p'][i],d['f']),(c['p'][i],c['f'][i])]]
 for m in labels:
  p=V[m,i];bt=b16.tree(p,t)
  count[m,i]=[len(b16.selfcheck(bt,t)),*[len(b16.hits(bt,x))for x in tr]]
  if 'all'not in sys.argv and np.any(count[m,i]) and i in (0,37,171,130,150,160):
   for n,ss in enumerate([b16.selfcheck(bt,t),*[np.asarray(b16.hits(bt,x)).reshape(-1,2) for x in tr]]):
    if len(ss):print(i,m,n,len(ss),np.unique(t[ss[:,:2]]) if not n else np.unique(t[ss[:,0]]),flush=True)
 if i==171:print('neutral',count[:,i].tolist(),flush=True)
print('best',[(int(i),count[i].sum(0).tolist())for i in sorted(labels,key=lambda j:count[j].sum())],flush=True)
np.save(T/'rollguardflags.npy',count)




