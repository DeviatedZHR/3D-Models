"""V36 shared sleeve and yoke fields in V35 A-pose world mm. No mutation."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
def step(a,b,q):
 t=max(0.,min(1.,(q-a)/(b-a)))
 return t*t*(3.-2.*t)
def unit(row):
 row={key:float(value)for key,value in row.items() if value>1e-7}
 q=sum(row.values());assert q>1e-8
 return {key:value/q for key,value in row.items()}
def shoulder(P,side):
 x,y,z=P;x=abs(x);suffix='.'+side.lstrip('.')
 crown=step(1225,1318,z)
 shoulder=step(24,109,x)*step(1218,1311,z)
 arm=step(107.-13.*crown,160.-9.*crown,x)
 return unit({'DEF-Shoulder'+suffix:(1-arm)*shoulder,'DEF-Chest':(1.-arm)*(1.-shoulder),'DEF-UpperArm_1'+suffix:arm})
def weld(P,side,part):
 z=side.lstrip('.');suffix='.'+z
 x,y,h=P;x=abs(x)
 fore='DEF-Forearm_2'+suffix
 e=.67555*(x-267.72)-.0347*(y-30.29)-.73658*(h-1147.43)
 if part in ('cuff','buckle'):return {fore:1.}
 if part=='inner':
  wrist=.12*step(183.,239.,e)
  return unit({fore:1-wrist,'DEF-Wrist'+suffix:wrist})
 if part=='hang':return {'DEF-UpperArm_1'+suffix:1.}
 if part=='sleeve':
  t=.6778*(x-100.53)+.0372*(y-21.11)-.7343*(h-1328.57)
  root=shoulder(P,z)
  twist=step(94.,180.,t)
  hinge=step(-54.,58.,e)
  roll=step(28.,103.,e)
  row={k:(1-twist)*(1-hinge)*v for k,v in root.items()}
  row['DEF-UpperArm_2'+suffix]=twist*(1-hinge)
  row['DEF-Forearm_1'+suffix]=hinge*(1-roll)
  row[fore]=hinge*roll
  return unit(row)
 raise ValueError(part)
def coords(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=np.array(e.matrix_world);P=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',P.ravel())
 assert len(P)==len(o.data.vertices)
 return 1000.*(P@m[:3,:3].T+m[:3,3])
def decal(s,arm,patch,rows):
 P=coords(arm);Q=coords(patch)
 F=np.array([f.vertices[:] for f in arm.data.loop_triangles])
 T=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
 out=[]
 for point in Q:
  pos,no,idx,dist=T.find_nearest(point)
  f=F[idx]
  u,v,w=[Vector(P[j]) for j in f]
  bary=np.array(barycentric_transform(pos,u,v,w,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))).clip(0,1)
  a={}
  for j,t in zip(f,bary):
   for key,weight in rows[j].items():a[key]=a.get(key,0)+weight*t
  out.append(unit(a))
 return out
def weights(s):
 A={}
 for part,label in [('inner','白色内袖'),('cuff','阔口袖筒'),('sleeve','连肩长袖'),('buckle','袖箍与星扣'),('hang','肩袖吊扣')]:
  for side in 'LR':
   name='31 · '+label+'.'+side
   o=s.objects.get(name)
   if o is None:continue
   rows=[weld(q,side,part)for q in coords(o)]
   A[name]=rows
   for row in rows:
    assert abs(sum(row.values())-1.)<1e-5 and all('Finger' not in key and s.objects['RIG_FEMEND'].data.bones[key].use_deform for key in row)
 arm=s.objects['31 · 连肩长袖.L'];patch=s.objects['视频补件 · 白色三角肩章']
 A[patch.name]=decal(s,arm,patch,A[arm.name])
 assert len(A)==10
 return A
