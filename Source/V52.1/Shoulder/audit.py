import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit import *
from mathutils.bvhtree import BVHTree
from itertools import combinations_with_replacement
def tree(i,q):return BVHTree.FromPolygons(q[i].tolist(),F[i].tolist(),all_triangles=True)
def hits(i,j,T,q):
 pairs=T[i].overlap(T[j])
 if i!=j:return set(pairs)
 pairs=np.array([(x,y) for x,y in pairs if x<y],int).reshape(-1,2)
 if not len(pairs):return set()
 a,b=pairs.T
 A=q[i][F[i]]
 d=A[a,:,None,:]-A[b,None,:,:]
 return set(map(tuple,pairs[np.min((d*d).sum(3),axis=(1,2))>4e-12].tolist()))
conf=make(0)
oth={i:tree(i,conf)for i in P if i not in which}
pairs=[(i,j)for i,j in combinations_with_replacement(sorted(P),2)if i in which or j in which]
ctrl={}

import bpy
def section(p,f,u,v,dist=30):
 u=u[[0,2]]
 v=v[[0,2]]-u;v/=np.linalg.norm(v)
 n=np.array([-v[1],v[0]])*np.sign(v[0])
 x=p[:,[0,2]]-u
 q=x@np.stack([n,v]).T
 q=np.c_[q[:,0],np.zeros(len(q)),q[:,1]]
 obj=cross(q,f,dist)
 return [float(obj[:,0].min()),float(obj[:,0].max())]

def r(x):return round(float(x),4)
guide=R/'V51.2/Body/body-E2.npz'
with np.load(guide)as f:g=f['guide_mm']
report={'version':'V52.1','scope':'Base shoulder fitting only. Before replacement of white/blue/side pieces. Static BVH pairs at neutral stance; self hits omit common or coincident vertices within 0.002 mm. Distinct object hits include seams, inlays and metal mounts. No motion or cache validation.','source':{p.relative_to(R).as_posix():sha(p) for p in [src,faces,bridge,guide]},'blender':bpy.app.version_string,'units':'mm','angles':'projected X-Z arm axes of E2 body guide; transverse offsets at 10-80 mm intervals, positive to outside','height_mm':h,'pair_count':len(pairs),'variants':{}}
e2=R/'V51.2/Temp/fit-E2.npz'
with np.load(e2)as base:assert np.array_equal(base['Game_0972'],conf[972])
for s,a in {'V52':0,**targets}.items():
 path=src if not a else D/(s+'.npz')
 with np.load(path)as base:q={int(k[-4:]):base[k]for k in base.files}
 expected=make(a)
 assert len(q)==128 and all(np.array_equal(q[i],expected[i])for i in F)
 diff=sorted(i for i in P if not np.array_equal(q[i],conf[i]))
 if a:assert diff==[937,938,939,954,958]
 t={**oth,**{i:tree(i,q)for i in which}}
 c=report['variants'][s]={'sha256':sha(path),'fixed_0972':True,'target_each_side_mm':a,'changed':diff,'width_mm':r(width(q)),'average_inset_per_side_mm':r(.5*(width(conf)-width(q))),'deformation':{},'axial':{},'contacts':{},'compared_to_V52':{},'new_pairs':[]}
 widths={}
 for k in (0,937,938,939,940,943,954,958,972,974):
  x=cross(q[k].astype(float)*1000,F[k],h)
  if not len(x):continue
  widths[k]=[r(np.min(x[:,0])),r(np.max(x[:,0]))]
 c['x_extents']=widths
 for k,j in [(938,37),(939,64)]:
  c['axial'][k]=[r(section(q[k].astype(float)*1000,F[k],g[j],g[j+2],d)[1])for d in range(10,81,10)]
 c['sleeve_body_distance_min']={k:r(min(t[972].find_nearest(x.tolist())[3]for x in q[k])*1000) for k in [938,939]}
 c['seams']={}
 for k,idx in B.items():
  if k=='joined':arr=idx
  else:arr=[[int(k[-3:]),i,j,l]for i,j,l in idx]
  gap=[np.linalg.norm(q[i][j]-q[m][n])*1000 for i,j,m,n in arr]
  c['seams'][k]={'count':len(gap),'max_mm':r(max(gap))}
  assert max(gap)==0
 for k in diff:
  p=q[k].astype(float)*1000;chg=np.any(q[k]!=conf[k],axis=1)
  def normal(v):
   a,b,c=v[F[k]].transpose(1,0,2);return np.cross(b-a,c-a)
  n,m=normal(P[k]),normal(p)
  d=np.linalg.norm(n,axis=1);e=np.linalg.norm(m,axis=1)
  mask=d>.01
  ang=np.degrees(np.arccos(np.clip(np.sum(n[mask]*m[mask],axis=1)/(d[mask]*e[mask]),-1.,1.)))
  v=widths.get(k,[])
  c['deformation'][k]=dict(moved_vertices=int(chg.sum()),z_min_moved=r(P[k][chg,2].min()),max_abs_delta_xyz=[r(x)for x in np.max(np.abs(p-P[k]),axis=0)],max_normal_turn_deg_above_0p005mm2=r(ang.max()),angle_over_90_from_dot=int((np.sum(n*m,axis=1)<0).sum()),area_ratio_min_max_above_0p005mm2=[r(xx)for xx in [np.min(e[mask]/d[mask]),np.max(e[mask]/d[mask])]])
 for i,j in pairs:
  H=hits(i,j,t,q)
  if a==0:ctrl[i,j]=H
  key=f'{i:04d}-{j:04d}'
  if H:c['contacts'][key]=len(H)
  baseline=ctrl[i,j]
  if H!=baseline:
   c['compared_to_V52'][key]=dict(baseline=len(baseline),current=len(H),added=len(H-baseline),dropped=len(baseline-H))
  if H and not baseline:c['new_pairs'].append(key)
  assert len(H)<=len(baseline)
  if 972 in (i,j):assert not H
 print(s,c['width_mm'],c['new_pairs'],c['sleeve_body_distance_min'],[v['angle_over_90_from_dot'] for v in c['deformation'].values()])
(D/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')

