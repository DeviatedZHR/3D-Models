from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from start529 import *
# Use the same strata and exact edge / triangle metric as the previous cut study.
source=(OLD/'Tools/section528.py').read_text(encoding='utf8')
exec(source[source.index('layer_info='):source.index('def inspect(')].replace('C.window.scene=sc;sc.frame_set(1);C.view_layer.update()','C.window.scene=sc;C.view_layer.update()'))
load(ROOT/'Blender/V52.9-基石少女.blend')
ss={s['trial']:s for s in B.scenes}
doc={};points={}
for key,sc in ss.items():
 n='C' if key.startswith('C')else key
 C.window.scene=sc;v8.inspect_links(sc)
 doc[n]={}
 for f in (1,0,13,25,37,85):
  sc.frame_set(f);C.view_layer.update();tris,ids,misc=gather(sc)
  d=doc[n][f]={}
  aux=read_meshes(sc,{'0938','0939','0943','0974','0958','0954','0000'})
  for a,(p,t)in aux.items():tris[a]=p[t]*[1,-1,1]
  for x in [0,-32,32,65,108]:
   d['X'+str(x)]={a:cut(t,0,x) for a,t in tris.items()}
  for z in (1350,1338,1323,1314,1300,1277,1372):
   d['Z'+str(z)]={a:cut(t,2,z) for a,t in tris.items()}
  def beam(t):
   g=t.copy();g[:,:,2]-=1323+g[:,:,0]*3/32;return cut(g,2,0)
  d['B']={k:beam(t)for k,t in tris.items()}
  if f==1:
   mid=d['X0'];tip=mid['crown'][:,:,2].max()
   top=probe(mid,0,tip-.2)
   nearests=nearest(tris,misc,tip,top['metal_rear'] and np.array([0.,top['crown_rear'],tip-.2]))
   sample={z:probe(mid,0,z) for z in [1350,1340,1323,1314,1300,1280,1260]}
   camera(sc,'match');C.view_layer.update()
   cam=sc.camera;dg=C.evaluated_depsgraph_get()
   mat=np.array(cam.calc_matrix_camera(dg,x=1440,y=1140)@cam.matrix_world.inverted())
   def proj(p):
    q=(p*[.001,-.001,.001])@mat[:3,:3].T+mat[:3,3];q[:,0]=(q[:,0]+1)*720;q[:,1]=(1-q[:,1])*570
    return q
   m=tris['metal'].reshape(-1,3);p=m[m[:,2]>1312];l,r=proj(np.array([p[p[:,0].argmin()],p[p[:,0].argmax()]]))
   lap=proj(tris['lapel'].reshape(-1,3))
   points[n]=dict(measurements=nearests,tipZ=tip,tipY=top['crown_rear'],axial=top['crown_inner'],wingWidth=float(np.ptp(p[:,0])),ratio=np.linalg.norm(l[:2]-r[:2])/np.ptp(lap[:,0]),sample=sample,joints=links.joints(sc))
   print('R',n,sample[1314]['rays']['inner'],nearests['ring']['inner']['mm'],nearests['tip']['inner']['mm'],points[n]['ratio'],flush=True)
  for a,g in d.items():
   for k,t in g.items():
    if a.startswith('X'):v=t[:,:,[1,2]]
    else:v=t[:,:,[0,1]]
    g[k]=np.round(v,2).reshape(-1,4).tolist()
for f1,t in [('metrics',points),('sections',doc)]:
 (ROOT/'Audit'/(f1+'.json')).write_text(json.dumps(t,ensure_ascii=False,separators=(',',':'),default=float),'utf8')

