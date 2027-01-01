"""Evaluate skin/lining/outer layers independently and verify true fingertip arc coverage.
Usage: blender ... -P zones.py -- /absolute/character.blend D 788 1094
All files are private to the script's own directory.
"""
import numpy as np,sys,bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
src,tag=args[:2];lo,hi=map(int,args[2:4])
p=Path(src);p=p if p.is_absolute() else root/p
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False);s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(t):return next(o for o in s.objects if o.name.startswith(t))
O=[sel('手掌与前臂.'+h) for h in 'LR']+[sel(n) for n in ('双腿 ·','35 · 安全','31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝')]
if tag=='seat':
 import runpy
 print('apply',runpy.run_path(str(root/'seat.py'))['apply'](s,701,1276,cache=root/'settle.npz'),flush=True)
s.frame_set(1000);dg=bpy.context.evaluated_depsgraph_get()
def verts(i,kind='co'):
 obj=O[i].evaluated_get(dg)
 assert np.max(abs(np.array(obj.matrix_world)-np.eye(4)))<1e-6
 v=obj.data.vertices;a=np.empty((len(v),3),'f');v.foreach_get(kind,a.ravel());return a
def bone(k):return np.array(B[k].matrix)
def triangles(i):
 mesh=O[i].evaluated_get(dg).data;tr=mesh.loop_triangles
 a=np.empty((len(tr),3),'i');tr.foreach_get('vertices',a.ravel());return a
def classify(i,h):
 x=verts(i);n=verts(i,'normal');W=bone('Wrist.'+h)
 q=(x-W[:3,3])@W[:3,:3]*1000; norm=n@W[:3,:3]
 inside=norm[:,0]*(2*i-1)>.22
 base=(q[:,1]>=3)&(q[:,1]<33)&inside&(abs(q[:,2])<26)
 core=(q[:,1]>=33)&(q[:,1]<74)&inside&(abs(q[:,2])<24)&(np.abs(q[:,0])<25)
 region=np.ones(len(x),'i')*7;region[q[:,1]<3]=8
 region[base]=0;region[core]=1
 for j,digit in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
  M=bone('Finger_'+digit+'3.'+h);u=(x-M[:3,3])@M[:3,:3]*1000;vn=n@M[:3,:3]
  # +z of distal phalanx is the flexor direction; include terminal tip, exclude nail sites.
  ids=(u[:,1]>1.6)&(u[:,1]<(26 if j==0 else 22))&(u[:,0]**2+u[:,2]**2<8.8**2)&(vn[:,2]+.47*vn[:,1]>.11)
  region[ids]=j+2
 return region
Z=[classify(i,h)for i,h in enumerate('LR')];FT=[triangles(i).tolist()for i in range(7)]
mask_file=root/'zone_ref.npy'
if tag in ('D','mask'): np.save(mask_file,np.array(Z))
if mask_file.is_file():
 fixed=np.load(mask_file);assert fixed.shape==np.array(Z).shape
 Z=[z for z in fixed]
I=[np.where(z<7)[0]for z in Z]
M=[[np.where(z[i]==j)[0]for j in range(7)]for z,i in zip(Z,I)]
N=[np.bincount(z,minlength=9).tolist()for z in Z];print('zones',N,flush=True)
# Direct self-overlap test on hand portions distal to first knuckle.
FTcircle=[np.array(a)for a in FT[:2]]
data=dict(frame=[lo,hi],regions=['root','palm','thumb','index','middle','ring','pinky','other','arm'],parts=[o.name for o in O],vertices=N,measure=['min_mm','p10_mm','median_mm','fraction_lt3','fraction_lt5'],frames={})
for f in range(lo,hi+1):
 s.frame_set(f)
 VA=[verts(i)*1000 for i in range(7)]
 alltrees=[BVHTree.FromPolygons(v.tolist(),a,all_triangles=True)for v,a in zip(VA,FT)]
 T=alltrees[:2];body=alltrees[2:]
 d={'mutual':len(T[0].overlap(T[1]))}
 d['internal']=[]
 for i,h in enumerate('LR'):
  W=bone('Wrist.'+h);q=(VA[i]-W[:3,3]*1000)@W[:3,1]
  A=FTcircle[i];result=0
  # Self overlap in evaluated distal finger geometry. Remove shared nodes.
  sub=A[q[A].mean(1)>55];g=BVHTree.FromPolygons(VA[i].tolist(),sub.tolist(),all_triangles=True)
  for m,n in g.overlap(g):
   if m<n and not any(a in sub[n] for a in sub[m]):result+=1
  d['internal'].append(result)
 for i,h in enumerate('LR'):
  Y=VA[i][I[i]].tolist()
  R=np.array([[t.find_nearest(z)[3]for z in Y]for t in body[2:]])
  u=R.min(0);v=R.argmin(0)
  metrics=[]
  for a in M[i]:
   b=u[a];metrics.append([*np.percentile(b,[0,10,50]).round(3).tolist(),round(np.mean(b<3),4),round(np.mean(b<5),4)])
  cuts=[];points=[];which=[]
  for t in body:
   c=T[i].overlap(t);cuts.append(len(c))
   if c:
    vtx=np.unique(np.array([FT[i][q[0]] for q in c]))
    points.append(np.bincount(Z[i][vtx],minlength=9).tolist())
   else:points.append([0]*9)
  # offsets for the centroids are measured in the original world coordinate frame
  xyz=[(VA[i][I[i][a]].mean(0)).round(3).tolist()for a in M[i]]
  which=[np.bincount(v[a][u[a]<5],minlength=3).tolist()for a in M[i]]
  d[h]=dict(gap=metrics,cut_pairs=cuts,cut_touching_vertices=points,under5_by_piece=which,world_mm=xyz)
 data['frames'][f]=d
 if f in (844,916,970,1000,1010,1055,1065,1081,1084,1088)or f%40==0:
  print(f,[(h,[a[0]for a in d[h]['gap']],d[h]['cut_pairs']) for h in 'LR'],flush=True)
(root/('zones_'+tag+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('done',flush=True)
