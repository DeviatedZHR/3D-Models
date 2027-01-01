"""V38 sleeve yoke field; evaluated rest correction. No topology/UV/texture modifications."""
import bpy,json,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
from mathutils.kdtree import KDTree
p=Path(__file__).resolve().parent
N=['35 · 肩缝 · 肩袖与开襟内侧衔接','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 钴蓝开襟与后腰','31 · 肩部翻领与兜帽','视频补件 · 白色三角肩章']
def pts(o):
 m=o.data;X=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',X.ravel());return X.astype(float)
def world(o):
 a=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.array(a.matrix_world)
 return (pts(a)@M[:3,:3].T+M[:3,3])*1000.
def smooth(a,b,w):
 t=np.clip((w-a)/(b-a),0,1);return t*t*(3-2*t)
def apply(s):
 old=s.frame_current;s.frame_set(1);O=s.objects;L=bpy.context.view_layer;L.update()
 obs=[O[n] for n in N];seam,arm,other,torso,yoke,pin=obs
 names=sorted(set([g.name for o in obs for g in o.vertex_groups]+['V36-Rigid-UpperArm_1.'+q for q in 'LR']))
 def field(o):
  q=np.zeros((len(o.data.vertices),len(names)))
  for v in o.data.vertices:
   for g in v.groups:q[v.index,names.index(o.vertex_groups[g.group].name)]=g.weight
  return q
 st={};X=[];W=[];idx={};end=0
 for o in obs:
  i,j=end,end+len(o.data.vertices);idx[o]=np.arange(i,j);end=j
  X.append(world(o));W.append(field(o))
 X=np.vstack(X);W=np.vstack(W);base=W.copy();chosen=np.zeros(len(X),bool)
 # Treat the mounting footprint as a rigid island, including coincident UV seams.
 F=np.array([q.vertices[:]for q in arm.data.loop_triangles])
 B=BVHTree.FromPolygons(X[idx[arm]].tolist(),F.tolist(),all_triangles=True)
 mounts=np.unique([F[B.find_nearest(q)[2]]for q in X[idx[pin]]])
 Q=X[idx[arm][mounts]]
 links=json.loads((p/'seams.json').read_text('utf8'))
 x,y,z=X.T;x=abs(x);sleeve=np.zeros(len(X),bool)
 sleeve[np.r_[idx[arm],idx[other]]]=True
 ax=.6778*(x-100.53)+.0372*(y-21.11)-.7343*(z-1328.57)
 e=.67555*(x-267.72)-.0347*(y-30.29)-.73658*(z-1147.43)
 # Widen the upper-arm hinge zone and avoid B-bone double twist at the button island.
 near=np.min(np.linalg.norm((X[:,None,:]*np.array([1,1,1])-Q[None,:,:]),axis=2),axis=1)
 near=np.minimum(near,np.min(np.linalg.norm((X[:,None,:]*np.array([-1,1,1])-Q[None,:,:]),axis=2),axis=1))
 mount=(1-smooth(2.,43.,near))*np.maximum(smooth(89,119,x),smooth(80,119,x)*smooth(1264,1302,z))
 mount=np.minimum(mount,np.maximum(smooth(99,137,x),smooth(1260,1300,z)))
 band=smooth(60,190,x);lower=(1-smooth(1210,1270,z))
 # propagate movement through the underarm gusset as one patch instead of across its 3 mm width
 axilla=np.exp(-((x-126)/24.)**2-((z-1235)/27.)**2-((y-20)/41.)**2)
 t=np.clip((x-120)*.012+0.26+.14*smooth(1230,1285,z),0,1)
 t=t*(1-.88*axilla)+.255*.88*axilla
 mix=smooth(62.,112.,x)*smooth(1155,1220,z)
 mix=np.maximum(mix,sleeve*(1-smooth(92,162,ax)))
 mix=np.where(sleeve,mix*(1-smooth(109,170,ax)),mix)
 mix=np.maximum(mix,mount)
 mix*=(1.-.75*(1-smooth(103.,114.,x))*smooth(-18.,-43.,y)*(1.-smooth(1270.,1308.,z)))
 mix[idx[seam]]=0;mix[idx[pin]]=0
 for q,sgn in [('L',1),('R',-1)]:
  ids=(X[:,0]*sgn>0)
  def group(key):return names.index(key+'.'+q)
  yaw=group('DEF-Shoulder');u=group('DEF-UpperArm_1');fix=group('V36-Rigid-UpperArm_1')
  W0=np.zeros_like(W)
  rad=smooth(1210,1310,z)*smooth(36,105,x)
  tilt=t+(1-t)*mount
  W0[:,names.index('DEF-Chest')]=(1-tilt)*(1-rad)
  W0[:,yaw]=(1-tilt)*rad
  W0[:,u]=tilt*(1-mount)
  W0[:,fix]=tilt*mount
  a=ids*mix;W+=(W0-W)*a[:,None]
  # Elbow hinge. Gradual transition into forearm rotation with an upstream twist buffer.
  h=ids*sleeve*smooth(-99,-45,e)*(1-smooth(45,83,e))
  U=group('DEF-UpperArm_2');F1=group('DEF-Forearm_1');F2=group('V36-Rigid-Forearm_2')
  be=smooth(-68.,69.,e);roll=smooth(28.,103.,e)
  W0.fill(0);W0[:,U]=1.-be;W0[:,F1]=be*(1-roll);W0[:,F2]=be*roll
  W+=(W0-W)*h[:,None]
 W[idx[pin]]=0;W[idx[pin],names.index('V36-Rigid-UpperArm_1.L')]=1
 for i,n,k,d in links:
  if O[n]in obs and d<.05:W[idx[seam][i]]=W[idx[O[n]][k]]
 W=np.maximum(W,0);W[W<1e-7]=0;W/=W.sum(axis=1)[:,None]
 # Write only changed weights, then invert the evaluated deformation at the A stand.
 oldco={o:pts(o)for o in obs};active={}
 for o in obs:
  ids=idx[o];sel=np.where(np.abs(W[ids]-base[ids]).max(1)>1e-6)[0]
  active[o]=sel
  if not len(sel):continue
  for g in o.vertex_groups:g.remove(sel.tolist())
  for k in np.where(np.any(W[ids[sel]]>0,axis=0))[0]:
   g=o.vertex_groups.get(names[k])or o.vertex_groups.new(name=names[k])
   for i in sel:
    t=float(W[ids[i],k])
    if t:g.add([int(i)],t,'REPLACE')
  o.data.update();o['V38_shoulder_targets']=', '.join(g.name for g in o.vertex_groups)
 for it in range(6):
  L.update();err=0.
  for o in obs:
   ds=(X[idx[o]]-world(o));err=max(err,float(np.linalg.norm(ds,axis=1).max()))
   if abs(ds).max()<.0004:continue
   loc=pts(o);ii=active[o];loc[ii]+=ds[ii]@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T*.001
   o.data.vertices.foreach_set('co',np.ascontiguousarray(loc,'f').ravel());o.data.update()
  if err<.001:break
 assert err<.03,err
 s.frame_set(old);L.update()
 return dict(weights={o.name:len(active[o])for o in obs},mount=mounts.tolist(),support='V36-Rigid-UpperArm_1.L',rest_error_mm=err)
