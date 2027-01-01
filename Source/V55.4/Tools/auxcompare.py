from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((Path(__file__).parent/'move.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
animate554()
def mesh(o):
 m=evaluate(o)
 d=m.data
 verts=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',verts.ravel())
 verts=verts@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation)
 return verts,[p.vertices[:] for p in d.polygons]
def test(t):
 s.frame_set(t);update()
 r={}
 a=ks.pose.bones['DEF-UpperArm_1.R'].head
 b=ks.pose.bones['DEF-Forearm_1.R'].head
 h=(a-b).angle(z)*180/np.pi
 for blend in [0., .4, .7]:
  for k in ['0937','0938','0939','0940','0941','0942','0943','0956']:
   keys=obj(k).data.shape_keys.key_blocks
   keys['V523_RelaxFit'].value=1.-blend
   left=keys.get('529 · 左臂保留垂放')
   if left:left.value=blend
  update()
  geo={k:mesh(obj(k)) for k in ['0937','0938','0939','0940','0941','0942','0943','0956','0972']}
  ts={k:BVHTree.FromPolygons(g[0].tolist(),g[1]) for k,g in geo.items()}
  flags={}
  for x in ['0938','0939','0941','0942']:
   for y in ['0972','0940','0943','0937']:
    j=len(ts[x].overlap(ts[y]))
    if j:flags[x[-2:]+'/'+y[-2:]]=j
   p=geo[x][1]
   j=sum(1 for i,j in ts[x].overlap(ts[x]) if i<j and not set(p[i]).intersection(p[j]))
   if j:flags[x[-2:]]=j
  r[blend]={k:g[0] for k,g in geo.items()}
  print(t,round(h,1),blend,flags,flush=True)
 print('extra.4 mm', {k:np.round(np.percentile(np.linalg.norm(q-r[0][k],axis=1),[90,100])*1000,1).tolist()for k,q in r[.4].items()},flush=True)
for t in [180,198,208,215,224,240,283,319]:test(t)
