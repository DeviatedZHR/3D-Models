from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'));sys.dont_write_bytecode=True
from start529 import *
from curve529 import ss
import sleeve529
sc=original();ss0={s['trial']:s for s in B.scenes}
def objects(sc):return {v8.getid(o):o for o in sc.objects if o.type=='MESH'}
rr=objects(ss0['RR2']);aa=objects(sc);uu=objects(ss0['UR2'])
print("Relax keys",[(i,len(o.data.vertices))for i,o in rr.items()if o.data.shape_keys and 'V523_RelaxFit'in o.data.shape_keys.key_blocks])
for i in ['Seat','Metal','0958','0943','0972']:
 print(i,[(a[i].name,[[float(g.weight)for g in a[i].data.vertices[0].groups]][0],np.max(abs(np.array(a[i].matrix_world)-np.eye(4))),a[i].data.shape_keys and [(b.name,b.value)for b in a[i].data.shape_keys.key_blocks[1:]if b.value>0])for a in [aa,rr,uu]])
rig=next(o for o in ss0['RR2'].objects if o.type=='ARMATURE')
print({b.name:[round(float(x),8) for x in b.matrix_basis.to_quaternion()] for b in rig.pose.bones if b.name.startswith('DEF-') and b.matrix_basis.to_quaternion().angle>.001})
sleeve529.setup(sc)
s='0538';names=['0937','0938','0939','0954','0958','0000','0010']
apply_pose(sc,37);d=read_meshes(sc,names+[s,'0972']);p,i=d[s]
tr={k:bvh(d[k])for k in names+['0972']}
x,y,z=p.T
def test(q):
 hp=bvh((q,i))
 return [len(hp.overlap(tr[k]))for k in names+['0972']]
for k in ['0010','0972','0538']:
 pts=d[k][0]
 print('bounds',k,[(z0,np.round(xyz.min(0),0).tolist(),np.round(xyz.max(0),0).tolist())for z0 in range(1400,1530,20) if len(xyz:=pts[(abs(pts[:,0])>52)&(abs(pts[:,2]-z0)<10)])])
print('base',test(p));print('size',p.shape)
fc=np.array([tr['0010'].find_nearest(v)[3] for v in p])
success=[]
for front in [26,40,52,68]:
 for dz in [0,18,24,30,36]:
  for sx in [-5,0,6]:
   q=p.copy()
   w=ss((abs(x)-54)/36)*ss((1538-z)/77)*ss((y+37)/48)
   q[:,0]+=w*x*(sx/118);q[:,1]+=w*front;q[:,2]+=w*dz
   t=test(q)
   success.append((sum(t),[front,dz,sx],t))
print('BEST',sorted(success)[:12],flush=True)