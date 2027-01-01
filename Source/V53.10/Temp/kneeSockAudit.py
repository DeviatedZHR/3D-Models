from pathlib import Path
import sys,numpy as np,json
from mathutils.bvhtree import BVHTree as BV
R=Path(__file__).resolve().parents[2]
files={'X1':'V53.10/Temp/knee5310.npz','W2':'V53.9/Temp/kneesweep.npz'}
report={'definition':'Self-intersection of each sock body (0959, 0960), pairs including ornaments (0965, 0966) and rear calf skin-to-stocking clearance at sampled vertices. Shared mesh points are excluded from self-intersection. Clearance is the minimum distance of central and outer calf samples to the opposite surface, not a global lower bound. Distances in mm.','frames':{}}
for lab,file in files.items():
 d=np.load(R/file);v=d['v'];p=v[0];s=d['socks'];u=d['st'];b=s[0]
 t=np.load(R/'V53.4/Temp/result.npz')['f']
 T=t[(p[t,2].min(1)>392)&(p[t,2].max(1)<590)]
 U=u[(b[u,2].min(1)>355)&(b[u,2].max(1)<590)&(u.max(1)<627)]
 i=np.flatnonzero((p[:,2]>434)&(p[:,2]<510)&(p[:,1]>20))
 j=np.flatnonzero((b[:,2]>409)&(b[:,2]<566)&(b[:,1]>20)&(np.arange(len(b))<627))
 records=[]
 for a,f in enumerate(d['frames']):
  C=BV.FromPolygons(v[a].tolist(),T.tolist(),all_triangles=True)
  S=BV.FromPolygons(s[a].tolist(),U.tolist(),all_triangles=True)
  h=min(C.find_nearest(s[a,r])[3] for r in j)
  jh=min(S.find_nearest(v[a,r])[3] for r in i)
  Z=BV.FromPolygons(s[a].tolist(),u.tolist(),all_triangles=True)
  pairs=[(l,k) for l,k in Z.overlap(Z) if l<k and not set(u[l])&set(u[k]) and np.linalg.norm(s[a,u[l],None]-s[a,u[k]],axis=2).min()>.0005]
  selfsum=sum(max(u[l].max(),u[k].max())<627 for l,k in pairs)
  records.append([int(f),int(selfsum),int(len(pairs)-selfsum),round(float(h),6),round(float(jh),6)])
 print(lab,np.min(records,axis=0),np.max(records,axis=0),records[160])
 report['frames'][lab]=records
report['fields']=['frame','socks_self_triangle_pairs','socks_and_ornaments_triangle_pairs','hem_vertices_to_skin_mm','skin_vertices_to_hem_mm']
(R/'V53.10/Audit/kneeSocks.json').write_text(json.dumps(report,indent=1))

