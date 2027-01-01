import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
import front538
s,oo,src=begin()
clips=[0,6,13,23,31,37,49,62,75,85,98,112,120,125,130,136,140,144,150,154,157,160,163,167,171]
o=oo['Dress'];activate(s,0);v,f,h=indexed(o,C.evaluated_depsgraph_get())
amp=np.ones(len(v));np.save(T8/'ease538.npy',amp)
front538.apply(s,oo,src)
a=o.data.shape_keys.key_blocks[-1];p=np.array([t.co[:] for t in a.data]);b=np.array([t.co[:] for t in o.data.shape_keys.key_blocks[0].data])
idx=np.flatnonzero(k.lens(p-b)>.00001)
dst=k.lens(v[idx,None,:]-v[None,idx,:])
for it in range(10):
 offenders=[]
 for frame in clips:
  activate(s,frame);dg=C.evaluated_depsgraph_get()
  p1,t1=geom(oo['0972'],dg);p2,t2=geom(o,dg)
  hit=hits(tree(p1,t1),tree(p2,t2))
  if len(hit):offenders.extend(t2[hit[:,1]].ravel().tolist())
  if it==0:
   val,tr,logs=chk(s,oo,frame)
   if any(j[0]!='0972_Dress'for j in logs):print('OTHER',frame,[q for q in logs if q[0]!='0972_Dress'],flush=True)
 print(it,len(offenders),len(set(offenders)),round(np.mean(amp[idx]),3),flush=True)
 if not offenders:break
 ids=np.isin(idx,np.unique(offenders))
 w=np.exp(-.5*(np.min(dst[:,ids],1)/7.5)**2)
 amp[idx]*=1-w*(.56 if it<4 else 1.)
 a.data.foreach_set('co',np.ascontiguousarray(b+(p-b)*amp[:,None],'f').ravel())
 o.data.update();C.view_layer.update();np.save(T8/'ease538.npy',amp)
print('zero',np.flatnonzero(amp==0),flush=True)

