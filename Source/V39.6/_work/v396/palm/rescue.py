"""Post-skin narrow-phase pass, after any upstream retarget and fabric evaluation.
No clip/character frame IDs. Return before writing animation if no body collision was found.
"""
from pathlib import Path
import runpy,numpy as np,bpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
def unit(x):return x/max(1e-8,np.linalg.norm(x))
def apply(s,start,end):
 src=s.frame_current;dg=bpy.context.evaluated_depsgraph_get()
 s.frame_set(start)
 O=[next(o for o in s.objects if o.name.startswith(n))for n in ('手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全')]
 def mesh(o):
  e=o.evaluated_get(dg);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
  w=np.array(e.matrix_world,'f');return 1000*(a@w[:3,:3].T+w[:3,3])
 def tri(o):
  tc=o.evaluated_get(dg).data.loop_triangles;t=np.empty((len(tc),3),'i');tc.foreach_get('vertices',t.ravel());return t
 F=[tri(o)for o in O];L=[f.tolist()for f in F]
 def bvh(x,i):return BVHTree.FromPolygons(x.tolist(),L[i],all_triangles=True)
 B=s.objects['RIG_FEMEND'].pose.bones;U=np.array([0.,0.,1.])
 def detection(frame,do_pose):
  s.frame_set(frame);X=[mesh(o)for o in O];lo=np.array([x.min(0)for x in X]);hi=np.array([x.max(0)for x in X])
  cache={};hits={};corr=np.zeros((2,3))
  def get(i):
   if i not in cache:cache[i]=bvh(X[i],i)
   return cache[i]
  for i in [0,1]:
   ids=[j for j in (2,3)if np.all(hi[i]>=lo[j])and np.all(hi[j]>=lo[i])]
   overlap={j:o for j in ids if len(o:=get(i).overlap(get(j)))}
   if not overlap:continue
   hits[i]={j:len(c)for j,c in overlap.items()}
   if not do_pose:continue
   T=np.stack([np.array(B['Thigh.'+h].head)*1000 for h in 'LR'])
   shoulder=unit(T[i]-T[1-i]);forward=unit(np.cross(shoulder,U))*(1-i*2)
   A=np.vstack([X[j][F[j][np.unique(np.array(c)[:,1])]]for j,c in overlap.items()])
   nrms=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
   mid=A.mean((0,1));radial=unit(mid-T[i]);side=unit(shoulder+.4*forward)
   if radial@shoulder<-.2:radial=unit(forward+.8*U)
   mean=unit(np.mean(nrms,0))
   if mean@radial<0:mean*=-1
   tests=[]
   for d in [mean,unit(mean+radial),unit(radial+side),radial,side,U,forward,unit(shoulder+.6*U)]:
    if np.linalg.norm(d)<.9 or any(n@d>.987 for n in tests):continue
    tests.append(d)
   def valid(delta):
    return not any(get(i).overlap(bvh(X[j]-delta,j)) for j in (2,3))
   best=27.;goal=None
   for axis in tests:
    for dist in [.7,1.5,3,6,12,19,25]:
     if dist>=best:break
     if valid(axis*dist):
      best=dist;goal=axis;break
   if goal is None:continue
   lo0,hi0=0.,best
   for _ in range(4):
    d=(lo0+hi0)*.5
    if valid(goal*d):hi0=d
    else:lo0=d
   step=goal*(hi0+1.15)
   corr[i]=step if valid(step)else goal*hi0
  return hits,corr
 frames=list(range(start,end+1));master=np.zeros((len(frames),2,10));out={'before':{},'after':{}}
 for iteration in range(3):
  Y=np.zeros_like(master)
  for f in frames:
   hits,tmp=detection(f,True)
   Y[f-start,:,:3]=tmp
   if iteration==0 and hits:out['before'][f]=hits
  ids=np.where(np.linalg.norm(Y[:,:,:3],axis=(1,2))>0)[0]
  if not len(ids):break
  Z=np.zeros_like(master);a=np.arange(len(master))
  for i in (0,1):
   js=np.where(np.linalg.norm(Y[:,i,:3],axis=1)>0)[0]
   if not len(js):continue
   kernels=np.exp(-.5*((a[:,None]-js)/1.45)**2);kernels[np.abs(a[:,None]-js)>5]=0.
   weights=kernels/np.maximum(kernels.sum(1,keepdims=True),1.)
   Z[:,i,:3]=weights@Y[js,i,:3]
  if np.linalg.norm((master+Z)[:,:,:3],axis=-1).max()>27:break
  runpy.run_path(str(p/'final.py'))['anim'](s,start,Z)
  master+=Z;frames=[start+i for i,d in enumerate(master)if np.max(np.abs(d))>1e-6]
 if np.any(master):
  for f in frames:
   hits,_=detection(f,False)
   if hits:out['after'][f]=hits
 else:out['after']=out['before']
 out['changes']={f+start:d[:,:3].round(6).tolist()for f,d in enumerate(master)if np.max(np.abs(d))>1.e-6}
 out['max_mm']=np.linalg.norm(master[:,:,:3],axis=-1).max(0).tolist();s.frame_set(src)
 return out

