import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from hits532 import *
k='R1'
d=dict(np.load(T/f'{k}.npz'));v=np.load(T/f'film{k}.npy',mmap_mode='r');fs=np.load(T/f'tris{k}.npy',mmap_mode='r')
base=np.load(T/'filmR0.npy',mmap_mode='r')
v=np.stack([np.load(T/'fast.npy')]*2);fs=np.load(T/'trisR0.npy',mmap_mode='r')
for t in [int(j) for j in sys.argv[sys.argv.index('--')+1:]]:
 g=faces(d,fs[t])
 def tree(a):
  sl,f,tr=g[a];q=np.asarray(v[t,sl],dtype='d')*.001
  return q,f,BVHTree.FromPolygons(q.tolist(),tr,all_triangles=True)
 for n in ('skin','inner','self','waist','coat','sideWhite','coatSide','sideSelf','coatSelf','midWhite','turnWhite','sideMid','sideTurn','midTurn','belt'):
  a,b=parts[n].split('/')
  q,f,bt=tree(a);r,u,ct=tree(b)
  ij=np.array([(i,j) for i,j in bt.overlap(ct)if (a!=b or (i<j and not set(f[i])&set(u[j]))) and np.min(np.linalg.norm(q[f[i]][:,None]-r[u[j]][None,:],axis=2))>.000002])
  if not len(ij):continue
  m=np.unique(u[ij[:,1]]);pos=v[0,g[b][0]][m];orig=base[0,g[b][0]][m]
  print(t,n,a,b,len(ij),len(m),'origL',orig.min(0).round(),'origH',orig.max(0).round(),'D',np.round(abs(pos-orig).max(0),1))
  if n in ('self','waist'):print(m[:12],orig[::max(1,len(orig)//5)].round(1)[:6])
  if t==1:np.save(T/('ids_'+n+'.npy'),m)
