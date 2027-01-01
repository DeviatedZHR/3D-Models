"""Separate seam coincidences from other intersections. Sample the original and new B1 performances."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
import numpy as np
from mathutils.bvhtree import BVHTree
def positions(k):
 o=evaluate(obj(k));m=o.data;m.calc_loop_triangles()
 pts=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',pts.ravel())
 pts=1000*(pts@np.asarray(o.matrix_world.to_3x3()).T+np.asarray(o.matrix_world.translation))
 tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
 return pts,tri
def tree(q):return BVHTree.FromPolygons(q[0].tolist(),q[1].tolist(),all_triangles=True)
def perimeter(o):
 a,t=o
 return np.linalg.norm(a[t]-a[t[:,[1,2,0]]],axis=2)
def measure(a,t):
 v,f=a;seg=v[f];area=.5*np.linalg.norm(np.cross(seg[:,1]-seg[:,0],seg[:,2]-seg[:,0]),axis=1)
 ratio=perimeter(a)/np.maximum(.05,t)
 return [float(area[np.max(ratio,axis=1)>1.2].sum()/area.sum()*100),float(np.percentile(ratio,95))]
def pointinfo(k,triangles,xyz):
 f=triangles[np.unique(xyz)]
 return f.flatten()
s.frame_set(171)
ref={k:perimeter(positions(k)) for k in ('0939','0940')}
obs={}
for fr in [171,74,80,85,89,96,100,105,37,160]+list(range(180,355)):
 s.frame_set(fr);update()
 objs={k:positions(k) for k in ('0939','0940','0943','0937','0938','0942','0941')}
 tree_map={k:tree(p) for k,p in objs.items()}
 P=evaluate(next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)).pose.bones
 row={'seams':{},'stretch':{k:measure(objs[k],ref[k]) for k in ref}}
 for name,side in [('0939','R'),('0938','L')]:
  sh=1000*np.array(P['DEF-UpperArm_1.'+side].head)
  elbow=1000*np.array(P['DEF-Forearm_1.'+side].head)
  down=(elbow-sh);down=down/np.linalg.norm(down)
  for key in ('0940','0943','0937'):
   p,a=objs[name];q,b=objs[key];hits=tree_map[name].overlap(tree_map[key])
   if hits:
    ii,jj=np.array(hits).T
    m=p[a[ii]];n=q[b[jj]]
    keep=np.linalg.norm(m[:,:,None]-n[:,None,:],axis=3).min(axis=(1,2))>.0005
    ext=float(np.max((m[keep].mean(axis=1)-sh)@down)) if keep.any() else None
    row['seams'][name+'/'+key]=[len(hits),int(keep.sum()),ext]
 obs[fr]=row
 if fr%35==0:print(fr,flush=True)
(base/'Audit'/('sleeves-'+tag+'.json')).write_text(json.dumps(obs,indent=1),'utf8')
