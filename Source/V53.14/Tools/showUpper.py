"""Visibility of rest-selected torso skin with the jacket, facing, hair and head removed.
Independent of the full-costume tests. Reuses a single subset of A1 body surface for both versions.
Run python -B Tools/showUpper.py A1 B1
"""
from showOcc import *
from scipy.spatial import cKDTree
H=R.parent/'V53.13/Temp'
if not FAST:raise RuntimeError('Run with the system Python and Open3D')
def rays(scene,pos,n):
 d=np.ascontiguousarray(np.c_[pos,n],'f')
 return scene.cast_rays(ray.core.Tensor.from_numpy(d),nthreads=3)['t_hit'].numpy()
def sample(points):
 aa,bb,cc=points.transpose(1,0,2)
 return points.mean(1),k.unit(np.cross(bb-aa,cc-aa))
def scan(tag):
 start=time.monotonic()
 w=np.load((H if tag=='A1' else T)/(tag+'.npy'),mmap_mode='r')
 if tag=='A1':
  with np.load(H/'A1_extra.npz') as e:
   lo=int(e['binding_start']);hi=lo+int(e['binding_count'])
   ep,ef=e['p'],e['f']
 else:
  with np.load(T/'B1_dress.npz') as d:dv,df=d['p'],d['f']
 def garment(i):
  if tag=='B1':
   fi=df[i] if df.ndim==3 else df
   return dv[i],fi[np.any(fi,1)]
  tri=trtime[i]if 0<i<171 else k.F
  active=ef[i][(ef[i].min(1)>=lo)&(ef[i].max(1)<hi)]
  return np.vstack((w[i],ep[i])),np.vstack((tri[k.fl=='Dress'],active+len(w[i])))
 file=T/'showUpper14.npz'
 if tag=='A1':
  p,n=sample(w[171][bfaces])
  x,y,z=p.T
  d=rays(tree(*garment(171)),p,n)
  hit=(d>.025)&(d<20)
  pool=hit&(np.abs(x)<130)&(z>=1180)&(z<1350)
  distance=cKDTree(p[~hit]).query(p)[0]
  ids=np.flatnonzero(pool&(distance>10))
  assert len(ids)>800
  np.savez(file,ids=ids,faces=bfaces[ids],rest=p[ids],dist=d[ids],margin=distance[ids])
 with np.load(file) as l:
  faces=l['faces']
  assert np.allclose(l['rest'],w[171][faces].mean(1),rtol=0,atol=.0005)
 out={'pool':len(faces),'directions':angles.tolist(),'selection':'F171 A1 skin triangle centroids in |x|<130 mm, 1180<=z<1350 mm. Outward normal intersects inner garment at 0.025..20 mm and nearest failing centroid >10 mm. Same body IDs both versions.',
 'method':'172 frames, opaque skin and dress only (including A1 dress binding). For each view, count unoccluded front-facing skin samples. Rays start at 0.001 mm above skin. No facing, waist guard or coat.',
 'units':'gap mm, first normal hit up to 20 mm. Per-frame arrays min/median/p95/max/hits/misses, only for the fixed sampled patch.',
 'rows':{},'gaps':{},'flags':[]}
 incidence=[]
 print(tag,'torso',len(faces),'samples',len(angles),'views',flush=True)
 for i in range(172):
  v,f=garment(i)
  p,n=sample(w[i][faces])
  d=rays(tree(v,f),p,n)
  best=d[d<20];sizes=np.percentile(best,[0,50,95,100]).round(4).tolist()+[len(best),len(faces)-len(best)]
  b=tree(np.vstack((w[i],v)),np.vstack([bfaces,f+len(w[i])]))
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
 (A/f'showUpper{tag}.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
 for tag in sys.argv[1:]:
  if tag in ('A1','B1'):scan(tag)
