"""Headless ROM & elastic strain check. Blender 5.3.1 -P check.py -- B.blend [output path].
Body reference is unmodified B. Independent of the subsequent hair, skirt and cuff computations."""
import sys,bpy,json,numpy as np,runpy
from pathlib import Path
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve() if args else p.parents[1]/'v385/B.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones;b=B['Properties_Character_Human']
X=runpy.run_path(str(p/'compress.py'))['X']
sel=lambda n:next(o for o in s.objects if o.name.startswith(n))
O=[sel(n) for n in ('35 · 肩缝','31 · 连肩长袖.L','31 · 钴蓝','31 · 肩部翻领','视频补件 · 白色三角肩章')]
s.frame_set(1);Q=[X(o)for o in O]
E=[np.array([e.vertices[:]for e in o.data.edges])for o in O[:2]]
def lengths(U,j):return np.linalg.norm(U[E[j][:,0]]-U[E[j][:,1]],axis=1)
rest=[lengths(U,j)for j,U in enumerate(Q[:2])]
from mathutils.kdtree import KDTree
W=np.vstack(Q[1:]);kdt=KDTree(len(W))
for i,q in enumerate(W):kdt.insert(q,i)
kdt.balance();L=np.array([(i,kdt.find(q)[1])for i,q in enumerate(Q[0])if kdt.find(q)[2]<.05])
def step(f):
 s.frame_set(f);P=[X(o)for o in O];U=np.vstack(P[1:])
 d=dict(sticky=float(b['ShoulderSticky.L']),joints_xyz=np.array([B[n+'.L'].head[:]for n in ['Wrist','UpperArm','Forearm','Shoulder','IK-Wrist']])*1000.,seams=float(np.max(np.linalg.norm(P[0][L[:,0]]-U[L[:,1]],axis=1))))
 for j in [0,1]:
  l=lengths(P[j],j)
  d['edges'+str(j)]=[float((l-rest[j]).max()),float(((l+1)/(rest[j]+1)).max()),float(l[396 if j==0 else 842]),float(l[289]) ]
 return d
T=list(range(721,777));out={}
for mode in ('B','diagnostic','adaptive','compression'):
 if mode=='diagnostic':b['ShoulderSticky.L']=.1;r.update_tag()
 if mode=='adaptive':
  b['ShoulderSticky.L']=1.;r.update_tag();s.frame_set(701)
  out['follow']=runpy.run_path(str(p/'adapt.py'))['apply'](s)
 if mode=='compression':out['relief']=runpy.run_path(str(p/'compress.py'))['apply'](s)
 rr={f:step(f)for f in T};q=np.stack([d['joints_xyz']for d in rr.values()])
 if mode=='B':base=q.copy()
 md=np.linalg.norm(q-base,axis=2)
 sp=np.linalg.norm(np.diff(q,axis=0),axis=2)
 spike=np.linalg.norm(np.diff(q,n=2,axis=0),axis=2)
 def dist(a,b):return np.linalg.norm(q[:,a]-q[:,b],axis=1)
 summary=dict(delta_peak=md.max(axis=0).round(5).tolist(),speed_peak_per_frame=sp.max(axis=0).round(4).tolist(),accel_peak_per_frame=spike.max(axis=0).round(4).tolist(),wrist_over_shoulder=float((q[:,0,2]-q[:,1,2]).max()),upperarm_length=[float(dist(1,2).min()),float(dist(1,2).max())],max_seam_gap_mm=max(x['seams']for x in rr.values()),max_edges=[np.max([d['edges'+str(j)]for d in rr.values()],axis=0).round(4).tolist()for j in [0,1]])
 print(mode,summary,flush=True)
 for d in rr.values():d['joints_xyz']=d['joints_xyz'].round(6).tolist()
 out[mode]=dict(summary=summary,frames=rr)
out.update(units='mm. Joint order Wrist.L, UpperArm.L (shoulder), Forearm.L (elbow), Shoulder.L (clavicle), IK-Wrist.L. Edges: max absolute positive extension, max regularized ratio (current+1)/(rest+1), length of seam 396 or sleeve 842, edge 289. Diagnostic .1 is measurement only, not exported to the rig.',coincident_seam_pairs=len(L),neutral_seam_396_289_sleeve_842=[rest[0][396],rest[0][289],rest[1][842]])
(Path(args[1])if len(args)>1 else p/'check.json').write_text(json.dumps(out,indent=1,ensure_ascii=False,default=float),'utf8')
