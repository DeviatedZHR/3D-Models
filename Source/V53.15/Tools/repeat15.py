from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
if 'B1' in sys.argv:
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.14/Tools'))
 from b14 import *
 get15=get14
else:from b15 import *
dest15=Path(__file__).resolve().parents[1]
import json
events=json.loads((dest15/'Audit/vis15Full.json').read_text())['seen']
report={}
for tag in ['B1','C1']:
 s,o,src=get15(tag,False)
 from mathutils.bvhtree import BVHTree
 import json,math
 t0=time.monotonic()
 # Reconstruct sample ids from the full-body triangles before the shoe clip mask.
 pool=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['faces']
 weights=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['bary'][:911]
 ids0=np.arange(911)
 srcface=pool[ids0]-len(k.v)
 assert len(srcface)==911 and weights.shape==(911,3)
 assert np.min(srcface)>=0
 clip=o['0972'].copy()
 for m in list(clip.modifiers):
  if m.type=='MASK':clip.modifiers.remove(m)
 s.collection.objects.link(clip)
 def bvh(p,f):
  return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 
 els=[0,25,40,60,-20,-35,-50];azs=list(range(-180,180,15))
 ang=np.array([(a,l) for l in els for a in azs])
 a,e=np.radians(ang).T
 dirs=np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],1)
 frames={};hits=[];verts=set()
 extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob!=clip and ob not in o.values()}
 objects={**o,**extras}
 wa=[n for n,ob in objects.items() if ob.get('waist13') or ob.get('waist15')]
 if tag in ('B1','C1'):
  assert len(wa)==1 and not objects[wa[0]].hide_render,wa
 print(tag,'shoulder',len(ang),'waist',wa,flush=True)
 from collections import Counter
 
 rows=[]
 for frame,ia,idx in events:
  s.frame_set(int(frame),subframe=frame%1);dg=C.evaluated_depsgraph_get()
  vs=[];fs=[];off=0
  for name,ob in objects.items():
   if ob.hide_render or ob.get('stool5311'):continue
   u,t=geom(ob,dg)
   if not len(t):continue
   vs.append(u);fs.append(t+off);off+=len(u)
  bt=bvh(np.vstack(vs),np.vstack(fs))
  where=idx if idx<1950 else idx+5060
  tri=coords(clip,dg).astype('f')[pool[where]-len(k.v)]
  w=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['bary'][where]
  cen=w@tri;n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n=n/np.linalg.norm(n)
  d=dirs[ia];a,b=ang[ia]
  def test(offset,dr,point=cen):
   return bt.ray_cast((point+offset*n).tolist(),dr.tolist())[0] is None
  detail=[test(offset,d) for offset in [.001,.005,.025,.05]]
  nearby=0
  for da in np.arange(-1,1.01,.25):
   for db in np.arange(-1,1.01,.25):
    az,el=np.radians([a+da,b+db]);dr=np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)])
    if n@dr>0:nearby+=int(test(.025,dr))
  u=tri[1]-tri[0];u=u/np.linalg.norm(u);v=np.cross(n,u)
  pts=[(i,j)for i in range(-10,11)for j in range(-10,11)if test(.025,d,cen+.1*(u*i+v*j))]
  rows.append(dict(frame=frame,sample=where,angle=[int(a),int(b)],incidence=float(np.degrees(np.arcsin(n@d))),free=detail,nearby=nearby,nearpoints=len(pts),anchor=cen.tolist()))
 report[tag]=rows
 print(tag,len(rows),sum(1 for q in rows if q['free'][2]),flush=True)
(dest15/'Audit/vis15Repeat.json').write_text(json.dumps(report))

