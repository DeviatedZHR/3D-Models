import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13base import *
import skin13
sc,oo,src=get12('Z1')
ob=skin13.apply(sc,oo,src)
print(ob.name,len(ob.data.vertices),[m.name for m in ob.data.materials],len(add_ons(sc,oo)),flush=True)
import json
dom=np.load(Path(__file__).with_name('skin13seam.npz'))
mix=dom['mix'];ia,ib=mix[:,:2].astype('i').T;mu=mix[:,2,None]
A0=(z>1150)&border&(abs(x)>42)&(z<1370)
B0=(z>1205)&(z<1365)&(abs(x)>78)&(abs(y)<85)
result={};err=[]
def ds(tr,ps):
 q=np.array([tr.find_nearest(x)[3]for x in ps])
 return np.percentile(q,[0,50,95,100]).round(5).tolist()
subset=[0,37,130,160,171] if 'brief' in sys.argv else [*range(172),*[j/8 for j in range(130*8,171*8) if j%8]] if 'full'in sys.argv else range(172)
for f in subset:
 sc.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 tri=parts(oo,dg,['0972','0940','Dress','Facing'])
 tr={n:tree(*tri[n])for n in tri}
 pt,fc=geom(ob,dg);tb=tree(pt,fc)
 d=tri['Dress'][0];tt=tr['0972'];edge=d[ia]+mu*(d[ib]-d[ia])
 v={'join':float(np.max(abs(pt[::2]-edge))),'skin':len(hits(tb,tt)),'self':len(selfcheck(tb,fc)),'coat':len(hits(tb,tr['0940'])),'facing':len(hits(tb,tr['Facing']))}
 if v['skin']or v['self']or v['coat'] or v['join']>.001:err.append((f,v));print('issue',f,v,flush=True)
 if f==int(f):
  old=D[int(f)]
  v.update(Z1rim=ds(tt,old[A0]),Z1seam=ds(tt,old[ia]+mu*(old[ib]-old[ia])),Z1side=ds(tt,old[B0]),A1rim=ds(tt,d[A0]),A1seam=ds(tt,pt[::2]),A1side=ds(tt,d[B0]),A1edge=ds(tt,pt[1::2]))
 if f%20==0 or 'brief'in sys.argv:print(f,v,flush=True)
 result[str(f)]=v
(A/'skin13summary.json').write_text(json.dumps(dict(frames=result,errors=err,rim=int(A0.sum()),side=int(B0.sum()),samples=len(mix))),encoding='utf8')
print('done',len(result),len(err),max(r['facing']for r in result.values()),flush=True)
