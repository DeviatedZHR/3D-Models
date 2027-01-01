from pathlib import Path
import sys,numpy as np
from mathutils.bvhtree import BVHTree as BV
R=Path(__file__).resolve().parents[2]
t=np.load(R/'V53.4/Temp/result.npz')['f']
for lab in sys.argv[sys.argv.index('--')+1:]:
 d=np.load(R/('V53.10/Temp/knee'+lab+'.npz'))
 v=d['v'];p=v[0];s=d['socks'];u=d['st'];b=s[0]
 T=t[(p[t,2].min(1)>392)&(p[t,2].max(1)<590)]
 U=u[(b[u,2].min(1)>355)&(b[u,2].max(1)<590)]
 i=np.flatnonzero((p[:,2]>434)&(p[:,2]<510)&(p[:,1]>20))
 j=np.flatnonzero((b[:,2]>409)&(b[:,2]<566)&(b[:,1]>20))
 print(lab,flush=True)
 for f in (150,156,158,160,162):
  a=d['frames'].tolist().index(f)
  C=BV.FromPolygons(v[a].tolist(),T.tolist(),all_triangles=True)
  S=BV.FromPolygons(s[a].tolist(),U.tolist(),all_triangles=True)
  h,g=min((C.find_nearest(s[a,r])[3],r)for r in j)
  jh,jg=min((S.find_nearest(v[a,r])[3],r)for r in i)
  print(f,h,b[g],jh,p[jg])

