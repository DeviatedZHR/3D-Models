import sys,math
from mathutils import Matrix
def tw(b,side,deg,split):
 sig=1 if side=='L'else -1
 q=b.bone.matrix_local.to_3x3().normalized()
 rot=Matrix.Rotation(math.radians(sig*deg),3,'Y')@Matrix.Rotation(math.radians(sig*split),3,'X')
 b.rotation_quaternion=b.rotation_quaternion@(q.transposed()@rot@q).to_quaternion()
def adapt(sc,k,y,x):
 from core10 import rigof,activate
 bs=rigof(sc).pose.bones;rows=[]
 for f in range(25,50):
  activate(sc,f)
  a=1-abs(37-f)/12;w=a*a*(3-2*a)
  for side in 'LR':
   b=bs['DEF-Forearm_1.'+side];tw(b,side,w*y[k-1],w*x[k-1])
   rows.append((b,f,b.rotation_quaternion.copy()))
   e=bs["DEF-Shoulder."+side]
   r=e.bone.matrix_local.to_3x3().normalized()
   from mathutils import Vector
   e.location=e.location+r.transposed()@Vector(((1 if side=="L"else -1)*[.001,.003,.004][k-1],0,[0,.001,.002][k-1]))*w
   rows.append((e,f,e.location.copy()))
 for b,f,q in rows:
  if len(q)==4:b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=b.name)
  else:b.location=q;b.keyframe_insert(data_path='location',frame=f,group=b.name)
 activate(sc,1)
if __name__=='__main__':
 from pathlib import Path
 sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
 from core10 import *
 from mathutils.bvhtree import BVHTree
 rr.load(D/args[0])
 for sc in B.scenes:
  if sc['trial']=='A0':continue
  activate(sc,37);ob=ids(sc);ar=rigof(sc);bs=ar.pose.bones
  pairs=[('0972','0972')]+[(a,b)for a in ['0010','0538','0972']for b in ['0935','0936','0938','0939','0941','0942','0954','0955','0956']]
  goal=[bs['DEF-Forearm_1.'+a].rotation_quaternion.copy() for a in 'LR']
  for deg,x in [(0,0),(3,0),(5,0),(7,0),(9,0),(11,0),(7,-2),(9,-2),(11,-2)]:
   for side,q in zip('LR',goal):
    b=bs['DEF-Forearm_1.'+side];b.rotation_quaternion=q;tw(b,side,deg,x)
   C.view_layer.update();dg=C.evaluated_depsgraph_get()
   maps={}
   for n in set(x for p in pairs for x in p):
    o=ob[n].evaluated_get(dg);m=o.data;m.calc_loop_triangles()
    vs=morph10.coords(m.vertices);fa=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',fa.ravel())
    if n=='0972':fa=fa[vs[fa].max(1)[:,2]>1400]
    maps[n]=vs[fa],BVHTree.FromPolygons(vs.tolist(),fa.tolist(),all_triangles=True)
   res=[]
   for a,b in pairs:
    va,ba=maps[a];vb,bb=maps[b];ij=ba.overlap(bb)
    if ij:
     i,j=np.array(ij).T;mask=np.linalg.norm(va[i,:,None]-vb[j,None,:],axis=-1).min((1,2))>.002
     if mask.any():res.append((a,b,int(mask.sum())))
   print(sc['trial'],deg,x, np.round(np.array(bs['DEF-Wrist.L'].head)*1000).astype(int),res,flush=True)
