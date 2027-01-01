"""Reproduce the first isolated-frame pilot, before changing the contact corridor."""
from constraints import *
from surface import scene,P
import json
x={k:v[0]*1000 for k,v in reader.read('legacy',[749]).items()}
s=scene((0,),x);co=scene((940,944,946),x)
res={'id':'E2a','frame':'legacy F749','single_frame':True,'order':['E0','E1','E2a']}
for k in [938,939]:
 M=Mesh(k)
 d=x[943][M.dest];X=M.e1(x[k][M.ix],d)
 z=pilot(M,X,d,s,co)
 res[str(k)]=[]
 for y in [x[k][M.ix],X,z]:
  ratio=length(y,M.e)/M.d
  j=ratio.argmax()
  row=dict(g_max_mm=float(norm(y[M.pin]-d).max()),depth_mm=max(0.,-float(query(y,*s,100.,True)[:,0].min())),stretch_p95_max=np.percentile(ratio,[95,100]).tolist(),fold90=int(sum(abs(signed(y,M.h))>np.pi/2)),worst_edge=M.ix[M.e[j]].tolist(),bind_mm=float(M.d[j]),edge_mm=float(M.d[j]*ratio[j]))
  res[str(k)].append(row)
  print(k,row,flush=True)
(P/'first_pilot.json').write_text(json.dumps(res,indent=1),'utf8')

