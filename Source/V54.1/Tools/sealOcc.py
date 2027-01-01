from pathlib import Path
import open3d as ray,numpy as np,json,time
R=Path(__file__).resolve().parents[1]
import hashlib
t=R/'Temp'/('study_'+hashlib.sha256(next((R.parent/'基石少女-V54.1-定档').glob('*.blend')).read_bytes()).hexdigest()[:10])
ang=np.array([(a,l) for l in [0,25,40,60,-20,-35,-50] for a in range(-180,180,15)])
a,e=np.radians(ang).T
dirs=np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],1)
rows=[]
start=time.monotonic()
for i in range(1369):
 f=t/f'{i}.npz';out=t/f'{i}.visible'
 if out.exists():
  rows.append(json.loads(out.read_text()));continue
 for _ in range(1500):
  if f.exists():break
  time.sleep(.5)
 for retry in range(15):
  try:
   with np.load(f) as d:
    p,faces,pos,n=[np.ascontiguousarray(d[z])for z in ['p','f','pos','n']]
   break
  except PermissionError:time.sleep(.15)
 else:raise PermissionError(f)
 assert np.isfinite(p).all() and np.isfinite(pos).all() and (np.linalg.norm(n,axis=1)>.99).all()
 scene=ray.t.geometry.RaycastingScene(nthreads=2)
 scene.add_triangles(ray.core.Tensor.from_numpy(p),ray.core.Tensor.from_numpy(faces))
 j,h=np.nonzero(dirs@n.T>1e-6)
 rays=np.empty((len(h),6),'f')
 rays[:,:3]=(pos+n*.025)[h];rays[:,3:]=dirs[j]
 covered=scene.test_occlusions(ray.core.Tensor.from_numpy(rays),nthreads=2).numpy()
 rec=dict(frame=i/8,tested=len(j),flags=np.c_[j[~covered],h[~covered]].tolist())
 out.write_text(json.dumps(rec));rows.append(rec)
 if i%50==0:print(i,len(rec['flags']),round(time.monotonic()-start,2),flush=True)
total=sum(len(q['flags'])for q in rows)
rays=sum(q['tested']for q in rows)
assert len(rows)==1369
print(len(rows),total,rays)
(R/'Temp/sealed/vis541.json').write_text(json.dumps(dict(total=total,rays=rays,angles=ang.tolist(),pools=[911,1039,228],method='front-facing, start +0.025 mm; primary surfaces in sub541.py',rows=rows)))
