from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
from mathutils import Vector
data=[]
for frame in range(129,139):
 s.frame_set(frame);dg=C.evaluated_depsgraph_get()
 ev=o['0940'].evaluated_get(dg);m=ev.data;m.calc_loop_triangles()
 t=m.loop_triangles[3823];ids=t.vertices[:]
 assert ids==(160,142,159),ids
 N=np.array([(ev.matrix_world.to_3x3()@m.corner_normals[i].vector)[:] for i in t.loops])
 v=np.array([(ev.matrix_world@m.vertices[i].co)[:] for i in ids])
 d=np.cross(v[1]-v[0],v[2]-v[0])
 area=np.linalg.norm(d)*500000;d/=np.linalg.norm(d)
 samples=np.array([[1/3]*3,[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]])@v
 visible=[]
 for elev in [-20,0,20]:
  for az in range(-150,151,30):
   a=np.radians(az);b=np.radians(elev)
   e=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
   count=0
   for p in samples:
    ok,hit,*etc=s.ray_cast(dg,Vector(p+e*2.),Vector(-e),distance=2.00002)
    if ok and np.linalg.norm(np.array(hit)-p)<.00002:count+=1
   if count:visible.append((elev,az,count))
 data.append(dict(frame=frame,area=area,n=d.tolist(),cn=N.tolist(),vis=visible))
 print(frame,round(area,2),d.round(3),N.mean(0).round(3),visible,flush=True)
(ROOT541/'Temp/clothfitvisible.json').write_text(json.dumps(data,indent=1),'utf8')
