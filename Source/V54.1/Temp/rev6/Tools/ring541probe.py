from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,coords
R=ROOT541;T=R/'Temp'
s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
K={};names=[]
for ob in s.objects:
 if ob.type!='MESH' or ob.hide_render:continue
 p,f=geom(ob,dg)
 if not len(f):continue
 key=next((j for j,q in o.items()if ob==q),ob.name)
 if p[:,2].min()>1010 or p[:,2].max()<730:continue
 if np.max(np.abs(p[:,0]))<220:continue
 print(key,ob.name,len(p),p.min(0).round(1),p.max(0).round(1),[m.name for m in ob.data.materials if m],flush=True)
 names.append(key);K[key]=p;K[key+'f']=f
np.savez(T/'ring541pose.npz',**K,keys=names)
