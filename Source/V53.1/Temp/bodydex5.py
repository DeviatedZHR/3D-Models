from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(root/"Temp/all1.blend");sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
import dermis531,hits53 as hit
e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
frame(sc,1);p=points(mesh(o));L=lambda a:np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1);w=L(p)
x,y,z=p[e].mean(1).T;flag=(w>2)&(abs(x)>=70)&(abs(x)<=200)&(z>=1150)&(z<1390)
print(dermis531.apply(sc,ob,*map(float,args)),flush=True)
hit.parts={k:v for k,v in hit.parts.items()if '0972' in v}
names=set('/'.join(hit.parts.values()).split('/'));hits={};res={}
data=[]
for j in range(172):
 activate(sc,j);q=points(mesh(o));r=L(q)[flag]/w[flag]
 key=o.data.shape_keys.key_blocks
 values=[round(k.value,3) for k in key if k.name.startswith('V531')]
 data.append([j,int((r>2).sum()),round(float(r.max()),4),values])
print('over', [d for d in data if d[1]]);print('worst',max(data[1:171],key=lambda x:x[2]))
