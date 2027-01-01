from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1];T=R/'Temp'
raw=np.load(T/'collarraw.npz');a=raw['0937'];b=np.load(T/'collarPeaks.npy')[4]
t=raw['0937f'];e=np.unique(np.sort(np.vstack([t[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
moved=np.linalg.norm(a-b,axis=-1).max(0)>.002
delta=np.linalg.norm(a-b,axis=-1)
e=e[moved[e].any(1)]
keep=np.ones(len(e),bool)
for v in (a,b):keep&=np.linalg.norm(v[171,e[:,0]]-v[171,e[:,1]],axis=-1)>1.
e=e[keep]
out={}
checks=json.loads((R/'Audit/collarProof.json').read_text())
for tag,p in [('A1',a),('prediction',b)]:
 l=np.linalg.norm(p[:,e[:,0]]-p[:,e[:,1]],axis=2);r=l/l[171]
 out[tag]={'all_peak':float(r.max()),'F037_peak':float(r[37].max()),'F037_p95':float(np.percentile(r[37],95)),'F037_p50':float(np.percentile(r[37],50))}
print(out)
out.update(scope='Tested as an isolated module over A1. Outer lapel 0937. Edges incident to a vertex displaced over 0.002 mm during the 172-frame sequence, both neutral lengths above 1 mm. Relative denominator per version at F171. Triangulation fixed at A1 F171.',edges=len(e),changed=int(moved.sum()),max_solver_difference_mm=max(r[0]for r in checks.values()),collision_categories=['self','skin','Facing','0940','Dress','0943 joint overlap'],frame_count=len(checks),collision_counts=np.sum([r[1]for r in checks.values()],axis=0).tolist())
print(str(out)[-380:])
(R/'Audit/collarKinematics.json').write_text(json.dumps(out,indent=1),'utf8')
