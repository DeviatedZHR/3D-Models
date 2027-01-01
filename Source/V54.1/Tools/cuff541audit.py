from pathlib import Path
import numpy as np,json,hashlib
R=Path(__file__).resolve().parents[1];T=R/'Temp'
A=R/'Audit/cuffFormal.json'
report=json.loads(A.read_text('utf8'))
assert report['hash']==hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
geom=np.load(T/'cuffFinal.npz')
mapping=np.load(R/'Tools/cuff541.npz')
for rec in report['topology']:
 k=rec['object'];I=mapping[k+'I'];p=geom[k];f=geom[k+'F']
 e=np.sort(f[:468,[[0,1],[1,2],[2,0]]].reshape(-1,2),1)
 e=np.vstack([e,e[:,::-1]])
 new=np.sort(f[468:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1)
 sections=np.c_[I,np.roll(I,-1)]
 rec.pop('inner_shared_edges',None)
 rec['original_ring_vertices_shared']=len(np.intersect1d(e,new))
 rec['directly_shared_edges']=sum(bool(np.any(np.all(e==q,1)))for q in sections)
 rec['other_edges_on_split_uv']=26-rec['directly_shared_edges']
 dist=np.linalg.norm(p[171,e][None]-p[171,sections][:,None],axis=-1).max(2)
 match=e[dist.argmin(1)]
 gap=np.linalg.norm(p[:,sections]-p[:,match],axis=-1).max(2)
 rec['geometrically_shared_edges']=int((gap.max(0)<.001).sum())
 rec['upper_edge_max_gap_mm']=float(gap.max())
 print(rec,flush=True)
A.write_text(json.dumps(report,indent=1),'utf8')
