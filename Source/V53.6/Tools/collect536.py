import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
sc,t,oo=start();modify(sc,oo,False)
o=oo['0940'];track(o)
if (U6/'tailor.npy').exists():
 d=np.load(U6/'tailor.npy');key=o.shape_key_add(name='temp',from_mix=False);key.value=1
 v=np.empty(d.shape,'f');key.data.foreach_get('co',v.ravel());key.data.foreach_set('co',np.asarray(v+.001*d,'f').ravel())
ps=[];fs=[];hits6=[];ct=[]
for f in range(172):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 v,T,mp=indexed(o,dg);g=tree(v,T)
 h=selfcheck(g,T);ps.append(v);fs.append(T)
 if len(h):hits6.append([f,np.c_[T[h[:,0]],T[h[:,1]]].tolist()])
 for n in ['Dress','0972']:
  b=tree(*geom(oo[n],dg));hh=hits(g,b)
  if len(hh):ct.append([f,n,len(hh)])
 if f%45==0:print('step',f,len(h),len(ct),flush=True)
print('ct',ct[:10]);print('self',sum(len(p) for _,p in hits6),len(hits6))
np.savez(U6/'co2.npz',p=ps,f=fs)
dump6('co2.json',hits6)
