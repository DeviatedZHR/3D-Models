from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree as BV
out=Path(__file__).resolve().parent
a=dict(np.load(out/('seamSample'+sys.argv[-1]+'.npz')))
keys=['0938','0939','0940','0943','0937','0972','Dress']
t={k:a[k+'t'] for k in keys}
report={}
for f in a['frames']:
 v={k:a[k+str(f)]for k in keys};trees={k:BV.FromPolygons(v[k].tolist(),t[k].tolist(),all_triangles=True) for k in keys}
 row=report[int(f)]={'hits':{},'anchor':{}}
 for k in keys[:3]:
  row['anchor'][k]=sum(trees[k].find_nearest(p)[3]<1e-6 for p in v['0943'])
  for l in (['0940','0943','0937','0972','Dress']if k!='0940'else ['0943','0972','Dress']):
   h=trees[k].overlap(trees[l])
   if not h:continue
   i,j=np.array(h).T;u,w=t[k][i],t[l][j]
   if l=='0943':
    m=np.linalg.norm(v[k][u][:,:,None]-v[l][w][:,None],axis=-1).min((1,2))>1e-6;u,w=u[m],w[m]
   if len(u)>0:row['hits'][k+'/'+l]=[len(u),u[0].tolist(),w[0].tolist()]
 if row['hits'] or list(row['anchor'].values())!=[33,35,97]:print(f,row,flush=True)
print('Audited',len(report),'frames',flush=True)
(out.parent/'Audit'/('seam'+sys.argv[-1]+'.json')).write_text(json.dumps(report,indent=1),'utf8')
