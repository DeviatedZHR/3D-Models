import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from skirt532 import *
from hits532 import hits,BVHTree
d=dict(np.load(U/'R0.npz'));lab=d['ids'][d['part']]
a,b=[np.load(U/f'filmR{i}.npy',mmap_mode='r')for i in (0,1)]
F=np.load(U/'trisR1.npy',mmap_mode='r')
sel={k:np.where(lab==k)[0] for k in ('Dress','0973','Cascade','0940')}
def tree(v,tri):
 q=v.astype('d')*.001;return q,tri,BVHTree.FromPolygons(q.tolist(),tri.tolist(),all_triangles=True)
p=a[0,sel['Dress']];x,y,z=p.T
mask=sm((x-80)/32)*sm((y+21)/25)*sm((z-974)/49)*sm((1110-z)/40)
for t in [0,131,134,137,139,140,142,150,152,169]:
 ix=F[t];ts={k:ix[lab[ix[:,0]]==k]-u[0]for k,u in sel.items()}
 oto=[tree(b[t,sel[k]],ts[k])for k in ('0973','Cascade','0940')]
 s=sel['Dress'];zero=a[t,s];dlt=b[t,s]-zero
 print(t,end=' ')
 for scale in [1,.93,.88,.83,.76,.67,.5,.35,.2,0]:
  q=tree(zero+dlt*(1-(1-scale)*mask[:,None]),ts['Dress'])
  issues=[hits(*q,*q,unique=True)]+[hits(*q,*h)for h in oto]
  if not any(issues):print(scale,end=' ')
 print()
