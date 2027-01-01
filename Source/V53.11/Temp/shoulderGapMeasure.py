from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from shoulderVisibility import *
sc,oo,src=get5311('Y3')
pp,t,b,d=observations(sc,oo)
dg=C.evaluated_depsgraph_get()
v,f=geom(oo['0972'],dg);a,b,c=v[t].transpose(1,0,2);normals=k.unit(np.cross(b-a,c-a))
for name in ['0937','Facing']:
 tr=tree(*geom(oo[name],dg))
 near=[tr.find_nearest(pt)[3]for pt in pp]
 along=[tr.ray_cast(pt,nm)[3]for pt,nm in zip(pp,normals)]
 print(name,np.percentile(near,[0,50,100]),np.percentile(along,[0,50,100]))

