"""CMU BVH adapter, using S1's gait solver and quiet-foot sole proxy."""
from pathlib import Path
import os,sys,json,hashlib,contextlib,io
os.environ['OPENBLAS_NUM_THREADS']='1'
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent/'V49/Motion'))
from bvh385 import Bvh,unit,length,inv,deform,axis,R,np,smooth
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from types import SimpleNamespace
solver=base/'Tools/stride56.py'
text=solver.read_text('utf8').replace('chi,4.1)','chi,0.9)')  # preserve brisk turns, no time remapping
kernel=compile(text[text.index('n=len(p);'):text.index('np.savez_compressed(')],str(solver),'exec')
def data(file):
 s=Bvh(file)
 p,m=s.fk(1)
 conv=np.array([[1.,0,0],[0,0,-1.],[0,1.,0]])
 p=p[::5]@conv.T*.0564444;m=conv@m[::5]
 idx=s.idx.copy()
 for side in ['Left','Right']:
  foot=p[:,idx[side+'Foot']];toe=p[:,idx[side+'ToeBase']]
  speed=length(np.gradient(foot,axis=0))*24
  w=speed<=np.percentile(speed,20)
  r=m[:,idx[side+'Foot']]
  x=unit(np.median(deform(inv(r[w]),unit((toe-foot)[w]*[1,1,0])),axis=0))
  f=deform(r,x)
  centre=foot.copy();centre[:,2]-=np.median(foot[w,2])
  span=np.median(length(toe-foot))
  for label,scale in [('SoleToe_Estimated',.88),('SoleHeel_Estimated',-.35)]:
   mark=centre+scale*span*f
   idx[side+label]=p.shape[1]
   p=np.concatenate((p,mark[:,None]),axis=1)
 q=np.array([[0.,1,0],[-1.,0,0],[0,0,1.]])
 m[:,idx['Head']]=m[:,idx['Head']]@q
 def angle(key):
  v=p[:,idx['Left'+key]]-p[:,idx['Right'+key]]
  return np.unwrap(np.arctan2(v[:,1],v[:,0]))
 phi=np.degrees(gaussian_filter1d(.6*angle("UpLeg")+.4*angle("Arm"),0.9))
 return p,m,SimpleNamespace(idx=idx,path=file,sha=s.sha),phi
def test(path,b=None,end=None):
 p,m,src,phi=data(path)
 rate=abs(np.diff(phi))*24;i=int(np.argmax(rate))
 if b is None:
  b=max(0,min(i-42,len(phi)-84));end=min(b+84,len(phi))
 print(path.stem,b,end,round(rate.max()),i,round(phi[end-1]-phi[b]),end=' ',flush=True)
 if max(rate)<165 and len(sys.argv)==1:print('-');return
 env=dict(globals(),src=src,p=p[b:end],m=m[b:end],lo=b*5+1,hi=(end-1)*5+1,rig=np.load(base/'Tools/rig.npz'))
 with contextlib.redirect_stdout(io.StringIO()):exec(kernel,env)
 stats=env['stats'];d=env['D']
 info=[round(max(stats[k][metric] for k in 'LR'),3)for metric in ('ik_error_mm','slip_mm','knee_delta_deg','peak_foot_delta_deg')]
 print(info,round(d['root'][:,2].min(),3),stats['min_shoe_distance_mm'],round(stats['separation']['peak_translation_mm']),[round(abs(np.diff(d['swing'+k])).max(),2)for k in 'LR'],flush=True)
 if len(sys.argv)>1:
  dest=base/'Tools/spinFast.npz'
  np.savez_compressed(dest,**d)
  stats.update(peak_rate_deg_s=float(abs(np.diff(np.rad2deg(d['yaw']))).max()*24),net_deg=float(np.rad2deg(d['yaw'][-1])),solver_hash=hashlib.sha256(solver.read_bytes()).hexdigest(),npz_hash=hashlib.sha256(dest.read_bytes()).hexdigest())
  (base/'Audit/spinFast.json').write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':
 if len(sys.argv)>1:test(base/'Motion'/sys.argv[1],*map(int,sys.argv[2:]))
 else:
  for f in sorted((base/'Temp').glob('spin*.bvh')):
   try:test(f)
   except Exception as e:print(e)


