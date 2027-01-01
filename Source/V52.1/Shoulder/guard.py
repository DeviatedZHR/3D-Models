"""Recalculate seam guards on each arm shell. Archived web indices only."""
import sys,json,csv
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
sys.dont_write_bytecode=True
from fit import D,R,F,P,B,sha,targets,src
control=R/'V52/Audit/Motion/mapping.npz'
with np.load(control)as a:M=dict(a)
splits=list(csv.DictReader(open(R/'V50.1/Mapping/splits.csv',encoding='utf-8-sig')))
archive={x:B[x]for x in B}
r={'source':sha(control),'scope':'Per-variant legacy V52 shoulder indices only. Geodesic guards require recalibration. No clearance or simulation guarantee. 0943 unchanged.', 'variants':{}}
for k in [937,938,939,940,943,974]:
 for t in ['vertex','face','corners']:archive[t+str(k)]=M[t+str(k)]
for tag,path in [('V52',src)]+[(n,D/(n+'.npz')) for n in targets]:
 with np.load(path)as a:q={int(x[-4:]):a[x].astype(float)*1000 for x in a.files}
 g=r['variants'][tag]={'sha256':sha(path),'guards':{}}
 dif=[]
 for row in splits:
  k=int(row['panel']);m=M[f'vertex{k}']
  if k in [937,938,939,940,943,974]:dif.append(np.linalg.norm(q[k][m[int(row['i'])]]-q[k][m[int(row['j'])]]))
 g['duplications']=len(dif);g['max_split_mm']=float(np.max(dif));assert g['max_split_mm']==0
 for k,width in [(937,24),(938,112),(939,112),(940,32)]:
  pts=q[k];m=M[f'vertex{k}']
  uniq,iv=np.unique(pts,axis=0,return_inverse=True);iv=iv.ravel()
  f=iv[F[k]]
  e=np.unique(np.sort(np.vstack([f[:,[i,(i+1)%3]]for i in range(3)]),axis=1),axis=0)
  lengths=np.linalg.norm(uniq[e[:,0]]-uniq[e[:,1]],axis=1)
  G=csr_matrix((lengths,e.T),shape=(len(uniq),len(uniq)))
  pins=np.unique(iv[m[M[f'V52_distance_mm{k}']==0]])
  d=dijkstra(G,directed=False,indices=pins,min_only=True)[iv[m]]
  old=M[f'guard{k}']
  if tag=='V52':assert np.array_equal(d.astype('f'),M[f'V52_distance_mm{k}'])
  mask=d<=width
  assert np.isfinite(d).all()
  changed=np.any(pts[m]!=P[k][m],axis=1)
  archive[f'{tag}_guard{k}']=mask
  archive[f'{tag}_distance_mm{k}']=d.astype('f')
  g['guards'][k]=dict(width_mm=width,changed_indices=int(sum(mask!=old)),n_guard=int(sum(mask)),moved_in_old_guard=int(sum(changed&old)),moved_in_new_guard=int(sum(changed&mask)),moved_at_seam=int(sum(changed&(d==0))))
  assert g['guards'][k]['moved_at_seam']==0
 print(tag,g['guards'],len(dif))
np.savez_compressed(D/'guard.npz',**archive);r['map_sha256']=sha(D/'guard.npz');(D/'guard.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),'utf8')

