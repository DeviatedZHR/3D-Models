import numpy as np,sys
from pathlib import Path
sys.path.insert(0,'V53.5/Tools')
import kit535 as k
x=dict(np.load('V52.9/Temp/ref/X.npz'))
r=dict(np.load('V53.3/Temp/refsX.npz'))
z=dict(np.load('V53.3/ProbeX/raw.npz'))
v=np.load('V53.8/Temp/W1.npy',mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]
j=dict(np.load('V53.8/Temp/W1_bones.npz'))
w=v[0];part=(w[:,0]>0)&(w[:,2]>460)&(w[:,2]<712);idx=np.flatnonzero(part);S=k.d['src'][idx];
from scipy.spatial import cKDTree as Tree
mask=np.flatnonzero((x['part']==9)&(x['p'][:,2]>367)&(x['p'][:,2]<820))
dist,B=Tree(x['p'][mask]).query(k.q[idx]);B=mask[B]
m=[list(x['n']).index('左'+b)for b in ('足D','ひざD','足首D')]
weight=np.array([np.where(x['ids'][B]==key,x['ws'][B],0).sum(1)for key in m]).T
h,t=weight[:,0],weight[:,1]
def rot(A,B):
 c=A[1]*B[2]-A[2]*B[1];u=A[1]*B[1]+A[2]*B[2];c,u=np.array([c,u])/np.hypot(c,u);return np.array([[1,0,0],[0,u,-c],[0,c,u]])
def lbs(base,js):
 b=x['loc'][m]
 p=(base-b[1])@rot(b[0]-b[1],js[0]-js[1]).T
 q=(base-b[1])@rot(b[2]-b[1],js[2]-js[1]).T
 return js[1]+h[:,None]*p+t[:,None]*q

st=np.load('V53.9/Temp/kneesweep.npz')
old=np.load('V53.9/Temp/kneeold.npz')
raw=np.load('V53.9/Temp/kneeraw.npz')
def ray(p,t,c,d):
 d=d/np.linalg.norm(d)
 a=p[t];a=a[(a[:,:,0].min(1)<c[0])&(a[:,:,0].max(1)>c[0])]
 normal=np.cross(d,[1,0,0])
 x,y,z=(a-c).transpose(2,0,1)
 u=(a-c)@normal
 l=(a-c)@d
 mat=np.stack([x,u,l*0+1],axis=1)
 good=abs(np.linalg.det(mat))>.000001
 beta=np.linalg.inv(mat[good])[:,:,2]
 val=(beta*l[good]).sum(1)
 return np.unique(np.round(val[(val>0)&(beta.min(1)>=-.000001)],2)).tolist()
def metrics(p,t,g):
 hip,center,ankle=g
 a,b=hip-center,ankle-center
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
 n=b-a@b*a;n=n/np.linalg.norm(n)
 m=a-a@b*b;m=m/np.linalg.norm(m)
 return [ray(p,t,center,a+b)] + [ray(p,t,center+a*j,n) for j in [65.,90.,120.]]+[ray(p,t,center+b*j,m) for j in [53.,66.,85.]]

import json,hashlib
report={'method':'Isolated pose539 + knee539 on W1. Native PMX knee was sampled in V53.3/Temp/refsX.npz via the project reference poses, not a native game clip. X leg landmarks are left D bone centers, W1 anchored to W1 PMX-D centers. In the corrected trials ray stations use matched X landmarks (sub-0.03 mm displacement). Left knee metrics use the exposed PMX skin only.','source_sha':str(x['sha']),'script_sha256':hashlib.sha256(Path('V53.9/Tools/knee539.py').read_bytes()).hexdigest(),'ray_description':'Move from the knee joint center along one bone, then perpendicular to it in the plane of the flexed leg, directed toward the opposite limb. Record nearest positive skin intersection in mm. A ray probes the surface directly. It does not measure total diameter. Bisector is unreliable for intersecting surfaces.','rays':['bisector','femur65','femur90','femur120','tibia53','tibia66','tibia85'],'frames':{},'intersection_fields':['both_leg_self_230_to_860mm_posed_Z','skin_0959','skin_0960','skin_0965','skin_0966'],'intersections_by_frame':st['log'].tolist(),'X_left_knee_self_intersection_pairs':{'0':0,'140':0,'150':28,'160':52},'reference_test':'PMX part 9 triangle pairs with positive X, bind z range 355–790 mm, no shared vertex or point pair closer than 0.0005 mm, Blender BVH overlap. Counts are triangle pairs, not independent defects.','neutral_max_diff_mm':dict(zip(['0','171'],np.linalg.norm(v[[0,171]]-st['v'][[0,171]],axis=2).max(1).round(6).tolist()))}
for i,f in [(1,150),(2,160)]:
 ix=list(r['frames']).index(f)
 js=r['joints'][ix,19:22]
 p0=j['src_heads'][f,m]
 face=r['f'][r['part'][r['f'][:,0]]==9]
 pg=report['frames'][str(f)]={'X':{'probes':[val[0]for val in metrics(r['v'][ix],face,js)]}}
 fd=np.flatnonzero((w[idx,2]>505)&(w[idx,2]<640))
 ref=r['v'][ix,B[fd]];assert len(fd)==233 and max(dist[fd])<.42
 for name,trial,centers in [('W1',v[f],p0),('pose_only',old['v'][i],js),('uncorrected_D',raw['v'][i],js),('corrected',st['v'][f],js)]:
  err=np.linalg.norm(ref-trial[idx[fd]],axis=1)
  pg[name]=dict(probes=[val[0]for val in metrics(trial,k.T,centers)],rms_mm=round(float(np.sqrt(np.mean(err**2))),3),med_mm=round(float(np.median(err)),3),p95_mm=round(float(np.percentile(err,95)),3),max_mm=round(float(np.max(err)),3),patella_mm=round(float(np.linalg.norm(trial[2314]-centers[1])),3))
 sim=lbs(x['p'][B],js)
 pg['X']['lbs_residual_max_mm']=float(np.max(np.linalg.norm(sim-r['v'][ix,B],axis=1)))
 pg['X']['patella_mm']=round(float(np.linalg.norm(r['v'][ix,B[idx==2314]][0]-js[1])),3)
 print(f,pg)
report['rms_method']='World-position RMS over 233 left knee vertices where 505 < Z < 640 in neutral. Correspondence from V53.4 unadjusted donor rest mesh into PMX slot 9, nearest rest match within 0.42 mm. No best-fit alignment. Median, P95 and max use the same distances.'
report['spans']={'select_W1_per_side':183,'select_V539_skin':1296,'select_V539_sock_mesh_counts':[96,96,42,21]}
Path('V53.9/Audit/knee539.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
