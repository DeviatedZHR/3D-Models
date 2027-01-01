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
for f in [16,19,21,23,25,27,30,33,35,37,85]:
 apply_pose(sc,f);d=read_meshes(sc,names+[s]);p,i=d[s];out=[]
 tr={k:bvh(d[k])for k in names}
 x,y,z=p.T
 w=ss((abs(x)-42)/52)*ss((1543-z)/86)*ss((y+52)/55)
 for a in [0,.25,.40,.50,.60,.7,.8,.9,1.0,1.12,1.25]:
  q=p.copy();q[:,0]-=a*w*x*.45;q[:,1]+=a*w*30;q[:,2]+=a*w*4
  hp=bvh((q,i))
  hh=[len(hp.overlap(tr[k]))for k in names]
  out.append([a,sum(hh[:6]),hh[6]])
 print('F',f,out,flush=True)
