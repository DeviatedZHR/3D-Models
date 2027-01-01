from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom
R=ROOT541;T=R/'Temp';s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
for key in ['0845','0846','0847','0972']:
 m=o[key];print(key,m.matrix_world,[(x.name,x.type)for x in m.modifiers],m.parent,m.parent_type,m.parent_bone,[(x.name,x.type)for x in m.constraints])
 if key!='0972':
  print(m.data.users,list(set(m.vertex_groups[g.group].name for v in m.data.vertices for g in v.groups if g.weight>.1)),m.data.shape_keys)
 else:
  src=next(mod.object for mod in m.modifiers if mod.type=='ARMATURE')
  for b in src.pose.bones:
   xyz=np.array(list(src.matrix_world@b.head))*1000
   if xyz[0]<-225 and xyz[1]<100 and xyz[2]<970:print(b.name,xyz.round(1),np.round(np.array(list(src.matrix_world@b.tail))*1000,1))
ss=[o[k]for k in ['0845','0846','0847']]
s0=o['0972'];meta=[];vertices=[]
for i in range(172):
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 p,f=geom(s0,dg)
 if i==0:
  v0=np.load(T/'ring541pose.npz')['0972'];x,y,z=v0.T
  pick=np.flatnonzero((x<-225)&(y<90)&(z<1000))
  tri=np.flatnonzero(np.all(np.isin(f,pick),1));index=np.zeros(len(p),'i');index[pick]=np.arange(len(pick));tf=index[f[tri]]
 vertices.append(p[pick]);meta.append(np.vstack([geom(k,dg)[0]for k in ss]))
np.savez(T/'ring541timeline.npz',p=np.array(vertices),f=tf,ids=pick,ring=np.array(meta))
