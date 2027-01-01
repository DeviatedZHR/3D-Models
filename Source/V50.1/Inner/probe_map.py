from verify import *
import fix
sys.path.insert(0,str(D.parent))
from readout import old
def vertex_normals(y):
 n=normals(y)
 U=np.zeros_like(y)
 for i in range(3):np.add.at(U,t[:,i],n)
 return U/np.maximum(1.e-10,norm(U)[:,None])
def test(fn):
 for name,index in [('guide',x)for x in (37,38,39)]+[('happy',47),('happy',52),('bend',77),('seat',117)]:
  z=old(name,index);ref=z['oldraw975']
  V=matrices(name,index)
  P=z['oldfinal975']
  Q=fix.fix975(ref,P)
  N=vertex_normals(ref)
  res=[]
  for a in fn(ref,P,Q,N):
   z['oldfinal975']=a
   q=triangle_stats(assemble('oldfinal',z),ref*1e3,V,'final',name,index)
   res.append([round(q['min_area_frac'],3),q['self_pairs'],q['trunk_pairs'],q['arms_pairs'],q['hands_pairs'],q['dress_pairs'],q['coat_pairs'],q['normal_vs_skin_over90']])
  print(name,index,res,flush=True)
if __name__=='__main__':
 def fn(raw,m,u,n):
  dn=dot(u-m,n)
  a=norm(u-m)
  for k in (0,.5,1,1.5):
   yield u+n*np.maximum(0.,k*a-dn)[:,None]
 test(fn)

