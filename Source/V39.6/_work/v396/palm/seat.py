"""Additional load transfer only after the sleeve and dress pressure has settled.
Regenerate on the clothed copy with the 39.6 contact layer enabled. None of the active
windows are time marks; openness and lap state drive the fit.
"""
from pathlib import Path
import bpy,numpy as np,runpy,sys
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
ops=runpy.run_path(str(p/'solve.py'));ss=ops['ss'];unit=ops['unit'];up=ops['U'];cast=ops['cast']
def solve(s,t0,t1,ctrl):
 Q=np.zeros((t1-t0+1,2,10));B=s.objects['RIG_FEMEND'].pose.bones
 def sel(a):return next(o for o in s.objects if o.name.startswith(a))
 O=[sel('手掌与前臂.'+h)for h in 'LR']+[sel(n) for n in ['31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝']]
 dg=bpy.context.evaluated_depsgraph_get()
 def verts(o):
  e=o.evaluated_get(dg);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());return 1000*a
 def tri(o):
  tc=o.evaluated_get(dg).data.loop_triangles;t=np.empty((len(tc),3),'i');tc.foreach_get('vertices',t.ravel());return t
 s.frame_set(t0)
 F=np.vstack([tri(o)+sum(len(verts(a))for a in O[2:i]) for i,o in enumerate(O[2:],2)]).tolist()
 zones=np.load(p/'zone_ref.npy')
 for idx in range(t1-t0+1):
  if ctrl[idx,:,7].max()<.03:continue
  f=t0+idx;s.frame_set(f);Z=np.vstack([verts(o)for o in O[2:]])
  tr=BVHTree.FromPolygons(Z.tolist(),F,all_triangles=True)
  L=np.array(B['Thigh.L'].head)-np.array(B['Thigh.R'].head);L[2]=0.;L=unit(L);forward=np.cross(L,up)
  for i,sign in enumerate([1,-1]):
   a=ss(ctrl[idx,i,7],.08,.95)
   if not a:continue
   M=np.array(B['Wrist.'+'LR'[i]].matrix);w=M[:3,3]*1000
   V=verts(O[i]);ids=np.unique(np.concatenate([np.arange(0,len(V),21),np.where(zones[i]<7)[0][::9]]))
   v=V[ids];ids=ids[((v-w)@M[:3,1])>-11];v=V[ids]
   zone=zones[i,ids];first=zone==0;center=zone==1;tips=(zone>=3)&(zone<7)
   def clearance(u):return -cast(u,tr,up,75)
   def turn(z,theta):return w+(z-w)@np.array(Quaternion(unit(theta),np.linalg.norm(theta)).to_matrix()).T if np.linalg.norm(theta)>1e-6 else z
   gaps=clearance(v);dist=gaps.min()
   if dist<-8 or dist>26:continue
   a*=ss(dist,-8,-1)*ss(dist,26,14)
   X0=L;X1=forward*sign
   def partial(x):
    return np.clip((clearance(turn(v,x*.025))-gaps)/.025,-180.,180.)
   dp,dr=partial(X0),partial(X1)
   pp,rr=np.meshgrid(np.linspace(-.107,.087,13),np.linspace(-.16,.16,15));pp,rr=pp.ravel(),rr.ravel()
   keep=gaps<55
   raw=gaps[keep]+pp[:,None]*dp[keep]+rr[:,None]*dr[keep]
   dz=np.clip(1.52-raw.min(1),-13.,3.5)
   costs=dz**2*.034+pp**2*124+rr**2*100
   for reg,weight,aim in [(first,.55,2.9),(center,1,2.5),(tips,1,2.7)]:
    if np.any(reg[keep]):costs+=weight*(raw[:,reg[keep]].min(1)+dz-aim)**2
   order=np.argsort(costs)[:4];best=1e9
   for k in order:
    vec=(X0*pp[k]+X1*rr[k]);Y=clearance(turn(v,vec))
    delta=np.clip(1.72-Y.min(),-13.,3.5)
    score=delta**2*.03+vec@vec*100
    for reg,weight,aim in [(first,.55,2.9),(center,1,2.5),(tips,1,2.7)]:score+=weight*(min(45,Y[reg].min())+delta-aim)**2
    if score<best:best=score;Q[idx,i,2]=delta*a;Q[idx,i,3:6]=vec*a
  if f%15==0:print('lap',f,Q[idx,:,:6].round(3),flush=True)
 Q=ops['shift'](Q);return Q
def apply(s,start,end,cache=None,source_ctrl=None):
 if cache is not None:q=np.load(cache)['q']
 else:q=solve(s,start,end,np.load(source_ctrl if source_ctrl is not None else p/'controls.npz')['q'])
 assert len(q)==end-start+1
 runpy.run_path(str(p/'final.py'))['anim'](s,start,q)
 return {'max_mm':np.abs(q[:,:,2]).max(0).tolist(),'max_angle':np.degrees(np.linalg.norm(q[:,:,3:6],axis=2).max(0)).tolist()}
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 bpy.ops.wm.open_mainfile(filepath=str((p/args[0]).resolve()),load_ui=False,use_scripts=False);s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 q=solve(s,701,1276,np.load(p/'controls.npz')['q']);np.savez(p/'settle.npz',q=q);print('done')
