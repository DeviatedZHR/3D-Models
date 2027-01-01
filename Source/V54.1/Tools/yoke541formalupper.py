"""Visibility of rest-selected torso skin with the jacket, facing, hair and head removed.
Independent of the full-costume tests. Reuses a fixed subset of A1 / C1 body surface for both versions.
Run python -B Tools/showUpper.py C1 D1
"""
from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R.parent/'V53.16';sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
sys.path.insert(0,str(A/'Tools'))
from showOcc import *
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R/'Audit'
from scipy.spatial import cKDTree
H=R.parent/'V53.15/Temp'
if not FAST:raise RuntimeError('Run with the system Python and Open3D')
def rays(scene,pos,n):
 d=np.ascontiguousarray(np.c_[pos,n],'f')
 return scene.cast_rays(ray.core.Tensor.from_numpy(d),nthreads=3)['t_hit'].numpy()
def sample(points):
 aa,bb,cc=points.transpose(1,0,2)
 return points.mean(1),k.unit(np.cross(bb-aa,cc-aa))
def scan(tag):
 start=time.monotonic()
 w=np.load(T/'yoke541formal_body.npz')['p']
 with np.load(T/(tag+'_dress.npz')) as d:dv,df=d['p'],d['f']
 def garment(i):
  fi=df[i] if df.ndim==3 else df
  return dv[i],fi[np.any(fi,1)]
 # Keep the 3,135 skin triangles used by both A1 and C1 at V53.15, even when the edge moves.
 file=R.parent/'V53.14/Temp/showUpper14.npz'
 with np.load(file) as l:
  faces=l['faces']-PC
  assert np.allclose(l['rest'],w[171][faces].mean(1),rtol=0,atol=.0005)
 out={'sha256':json.loads((A/'yoke541formal.json').read_text())['sha256'],'pool':len(faces),'directions':angles.tolist(),'selection':'F171 A1 fixed at V53.15. Skin triangle centroids in |x|<130 mm, 1180<=z<1350 mm. Outward normal intersects inner garment at 0.025..20 mm and nearest failing centroid >10 mm. Same body IDs both versions.',
 'method':'172 frames, opaque skin and dress only. For each view, count unoccluded front-facing skin samples. Rays start at 0.001 mm above skin. No facing, waist guard or coat.',
 'units':'gap mm, first normal hit up to 20 mm. Per-frame arrays min/median/p95/max/hits/misses, only for the fixed sampled patch.',
 'rows':{},'gaps':{},'flags':[]}
 incidence=[]
 print(tag,'torso',len(faces),'samples',len(angles),'views',flush=True)
 for i in range(172):
  v,f=garment(i)
  p,n=sample(w[i][faces])
  d=rays(tree(v,f),p,n)
  best=d[d<20];sizes=np.percentile(best,[0,50,95,100]).round(4).tolist()+[len(best),len(faces)-len(best)]
  b=tree(np.vstack((w[i],v)),np.vstack([k.T,f+len(w[i])]))
  dots=dirs@n.T
  free=batch(b,p+n*.001,dots)
  incidence.extend(np.degrees(np.arcsin(np.clip(dots[free],0.,1.))).tolist())
  vals=free.sum(1)
  out['rows'][str(i)]=vals.tolist();out['gaps'][str(i)]=sizes
  for j in np.flatnonzero(vals):
   out['flags'].append([i,angles[j].tolist(),np.flatnonzero(free[j]).tolist()])
  if i%40==0 or i in [37,130,171]:
   print(tag,i,vals.max(),sizes,round(time.monotonic()-start,1),flush=True)
 hit=np.asarray(incidence)
 g=out['grazing']={'offset_mm':.001,'reference':'Inclination to the tangent plane of the sampled skin triangle, degrees. 0 is parallel to skin, 90 is normal. No grazing hits are omitted.',
 'rays':len(incidence),'unique_samples':len(set(k for _,_,ids in out['flags']for k in ids)),
 'direction_times':len(out['flags']),'frames':len(set(i for i,_,_ in out['flags'])),
 'angles_deg_median_p95_max':np.percentile(hit,[50,95,100]).round(6).tolist() if hit.size else [],
 'threshold_exceedance':{str(a):int(np.count_nonzero(hit>a))for a in (1,3,5,10,20)}}
 assert len(incidence)==sum(map(sum,out['rows'].values()))
 print(tag,json.dumps(g),flush=True)
 print('Peak',np.max(list(out['rows'].values())),'visible frames',sum(max(a)>0 for a in out['rows'].values()),'gap max p95',np.max(list(out['gaps'].values()),axis=0)[2],flush=True)
 (A/f'{tag}Upper.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
 for tag in sys.argv[1:]:
  if tag.startswith('yoke541'):scan(tag)
