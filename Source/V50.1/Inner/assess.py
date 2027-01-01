from basis import *
from make import patch
import fix
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from geometry import gap,intersections
os.environ['NUMBA_CACHE_DIR']=str(Path(__file__).resolve().parent/'jit')
def nrm(y,t):
 a,b,c=y[t].transpose(1,0,2);return np.cross(b-a,c-a)
def norm(a):return np.linalg.norm(a,axis=-1)
def grade(y,f,ref):
 E=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[0,2]],f[:,[1,2]])),axis=1),axis=0)
 edge=lambda a:norm(a[E[:,0]]-a[E[:,1]])
 ratio=edge(y)/np.maximum(edge(ref),1e-8)
 area=norm(nrm(y,f))/np.maximum(norm(nrm(ref,f)),1e-9)
 return [area.min(),int((area<.1).sum()),np.quantile(ratio,.95),ratio.max()]
examples=[('seat',i)for i in [64,106,107,108,117]]+[('bend',77),('guide',38),('happy',52),('young',10),('left',63)]
def test():
 i,J,W=patch()
 for name,j in examples:
  R,B,V,d=get(name,j);old=lbs(p,ids,w,R,B);new=lbs(p,J,W,R,B)
  print(name,j)
  for Q in [old,new]:
   g=gap(V/1000,Q/1000)
   h=gap((V+d)/1000,Q/1000)
   print(' ',[(int((m[:,0]<-2).sum()),int((m[:,1]>1).sum()),round(float(m[:,0].min()),2)) for m in [g,h]],np.round(grade(Q,t,p),2),intersections(946,Q/1000,np.ones(len(p),bool))[:2])
if __name__=='__main__':test()

