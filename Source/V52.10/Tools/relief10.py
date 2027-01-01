import numpy as np,math,sys,bpy
from mathutils import Matrix
def tweak(b,side,deg):
 q=b.bone.matrix_local.to_3x3().normalized();sign=1 if side=='L'else -1
 # Rest-space abduction applied about the upper-arm origin
 r=q.transposed()@Matrix.Rotation(-sign*math.radians(deg),3,'Y')@q
 b.rotation_quaternion=r.to_quaternion()@b.rotation_quaternion
def adapt(sc,k,angles):
 from core10 import rigof,activate
 bs=rigof(sc).pose.bones
 rows=[]
 for f in range(1,110):
  g=max(0.,1.-min(abs(f-1),max(0,73-f))/10.)
  if not g:continue
  activate(sc,f)
  for side in 'LR':
   w=g*g*(3-2*g)
   if side=='R' and f>=73:w*=min(1.,max(0.,(84-f)/11.,(f-100)/9.))
   b=bs['DEF-UpperArm_1.'+side];tweak(b,side,w*angles[k-1])
   rows.append((b,f,b.rotation_quaternion.copy()))
 for b,f,q in rows:
  b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=b.name)
 activate(sc,1)
if __name__=='__main__':
 from pathlib import Path
 sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
 from core10 import *
 from mathutils.bvhtree import BVHTree
 rr.load(D/args[0])
 for sc in B.scenes:
  if sc['trial']=='A0':continue
  activate(sc,1);ob=ids(sc);ar=rigof(sc);bs=ar.pose.bones
  pairs=[('0972','Dress'),('0972','0937'),('0972','0940'),('0972','0938'),('0972','0939'),('0938','0940'),('0939','0940'),('0941','0940'),('0942','0940'),('0937','0940'),('0972','0941'),('0972','0942'),('0972','0954')]
  for deg in [0,1,2,3,4,5,6,7]:
   if deg: 
    for side in 'LR':tweak(bs['DEF-UpperArm_1.'+side],side,1)
   C.view_layer.update();dg=C.evaluated_depsgraph_get()
   maps={}
   for n in set(x for p in pairs for x in p):
    o=ob[n].evaluated_get(dg);m=o.data;m.calc_loop_triangles()
    vs=morph10.coords(m.vertices);fa=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',fa.ravel())
    maps[n]=vs[fa],BVHTree.FromPolygons(vs.tolist(),fa.tolist(),all_triangles=True)
   res=[]
   for a,b in pairs:
    va,ba=maps[a];vb,bb=maps[b];ij=ba.overlap(bb)
    if ij:
     i,j=np.array(ij).T;mask=np.linalg.norm(va[i,:,None]-vb[j,None,:],axis=-1).min((1,2))>.002
     if mask.any():res.append((a,b,int(mask.sum()),np.round(va[i[mask]].mean((0,1))).astype(int).tolist() if deg==0 else '-'))
   print(sc['trial'],deg,res,flush=True)
