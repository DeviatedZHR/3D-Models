from skirt_check import *
import fix
from scipy.spatial import cKDTree
def smooth(p,D,h,rad):
 d,i=cKDTree(p).query(p,k=h)
 w=np.exp(-.5*(d/rad)**2);w/=np.maximum(1.e-8,w.sum(1,keepdims=True))
 return np.einsum('ij,ijk->ik',w,D[i])
def test():
 z=np.load(D.parent/'Trial/seat-107.npz');R,B,V,d=get('seat',107);Q=z['oldpose'][sk.sel(946)].astype(float)
 E=fix.skirt(Q,R,B*.001,z['pose972']);N=np.linalg.norm(E,axis=1)
 for r in [.026,.04,.055,.1]:
  for h,rad in [(64,.022),(96,.029),(150,.033)]:
   e=E/(1+(N/r)**2)[:,None]
   E2=smooth(p*.001,e,h,rad)
   for steps in [1,2]:
    if steps==2:E2=smooth(p*.001,E2,h,rad)
    q=Q+E2
    y=stats(z['pose972'],q,'pose','seat',107)
    print(r,h,steps,y['self_pairs'],round(y['self_mm']),round(y['264_mm'],2),y['f417_over2mm'],y['apron_over2mm'],round(np.max(np.linalg.norm(E2,axis=1))*1000,2),flush=True)
if __name__=='__main__':test()

