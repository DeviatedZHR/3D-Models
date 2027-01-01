"""Compare the rest data of six candidates to R2. Treat derived triangles separately."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1]
hand=json.loads((D/'Mapping/handoff.json').read_bytes())
check=json.loads((D/'Audit/check.json').read_bytes())
assert hand['blend']==check['sha256']
assert hashlib.sha256((D/'Mapping/Rest.npz').read_bytes()).hexdigest()==hand['rest_sha256']
result=dict(sha256=hand['blend'],units='mm',cases={})
m=np.load(D/'Mapping/Rest.npz',allow_pickle=False)
r={k[4:]:m[k] for k in m.files if k.startswith('RR2_')}
p=r['Metal_position'];tri=r['Metal_faces']
lab=np.full(len(p),-1)
lab[tri.ravel()]=np.repeat(r['Metal_parts'],3)
assert (lab>=0).all() and len(r['Metal_H0_copy'])==340
for v in ('C1','C2','C3','D1','D2','D3'):
 pref='R'+v+'_'
 diff=[k for k in r if not np.array_equal(r[k],m[pref+k])]
 assert set(diff)<=set('Metal_position Metal_faces Metal_tri_loops Metal_corner_normal'.split()),(v,diff)
 assert 'Metal_position' in diff
 h=hand['panels']
 for k in ('Metal','Seat','Pin','0948','0949','0950'):
  assert h['R2'][k]['slots']==h[v][k]['slots'] and h['R2'][k]['groups']==h[v][k]['groups']
 q=m[pref+'Metal_position'];idx=r['Metal_H0_copy']
 assert np.array_equal(q[:,[0,2]],p[:,[0,2]]) and np.array_equal(q[idx],p[idx])
 dv=(q.astype('d')-p)*[1000,-1000,1000]
 assert not np.any(dv[np.isin(lab,[0,3,7,11,14])])
 t=m[pref+'Metal_faces']
 uv=m[pref+'Metal_uv_PMX_UV'][m[pref+'Metal_tri_loops']].astype('d')
 a,b=(uv[:,1]-uv[:,0]),(uv[:,2]-uv[:,0])
 area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
 skin=q[t].astype('d')*1000
 surf=np.linalg.norm(np.cross(skin[:,1]-skin[:,0],skin[:,2]-skin[:,0]),axis=1)*.5
 p0=p[t].astype('d')*1000
 base=np.linalg.norm(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]),axis=1)*.5
 zero=int((area<=1e-14).sum())
 # One H0 threading-loop triangle has a point UV on the original artwork.
 uv0=r['Metal_uv_PMX_UV'][r['Metal_tri_loops']].astype('d')
 a0,b0=uv0[:,1]-uv0[:,0],uv0[:,2]-uv0[:,0]
 z0=np.where(np.abs(a0[:,0]*b0[:,1]-a0[:,1]*b0[:,0])*.5<=1e-14)[0]
 zc=np.where(area<=1e-14)[0]
 assert zero==1 and np.array_equal(zc,z0) and np.all(r['Metal_parts'][zc]==0)
 assert np.array_equal(uv[zc],uv0[z0]) and np.array_equal(t[zc],tri[z0]) and surf.min()>1e-9
 assert np.max(abs(dv[:,[0,2]]))==0
 sc=[check['stats'][a+v] for a in 'RAUB']
 result['cases'][v]=dict(rest_equal=len(r)-len(diff),changed=diff,
  preserves_source_polygon_loops=True,ring_unchanged=len(idx),
  frontal_XZ_max_change_mm=0,depth_shift_minmax_mm=[float(dv[:,1].min()),float(dv[:,1].max())],
  metal_vertices=len(q),metal_changed=int((dv!=0).any(1).sum()),uv_zero=zero,uv_zero_inherited_H0_indices=zc.tolist(),uv_zero_excluding_threading_loop=0,
  triangles=len(t),min_triangle_mm2=float(np.min(surf)),area_ratio_p05_50_95=np.quantile(surf/base,[.05,.5,.95]).tolist(),
  reoriented_triangulation_rows=int(np.sum((tri!=t).any(1))),contact_groups_checked=sum(o['contacts']['checked'] for o in sc),hits=sum(len(o['contacts']['hits']) for o in sc))
 print(v,len(r)-len(diff),len(q),result['cases'][v]['metal_changed'],len(t),zero,round(surf.min(),8))
dest=D/'Audit/protection.json'
if '--verify' in sys.argv:assert result==json.loads(dest.read_bytes())
else:dest.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf-8')

