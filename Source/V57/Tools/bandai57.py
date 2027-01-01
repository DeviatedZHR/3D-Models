"""Use the R1 stride solver unmodified with calibrated Bandai Y-up 30 Hz BVH streams.
Run from D:/model with python -B -X utf8 V57/Tools/bandai57.py [b57Left ...].
The six entries below select entire inputs only. Diagnostics are written next to the manifest.
"""
from pathlib import Path
import json,hashlib,sys,os,contextlib,io
os.environ['OPENBLAS_NUM_THREADS']='1'
base=Path(__file__).resolve().parents[1]
motion=base.parent/'V49/Motion'
sys.path.insert(0,str(motion))
from bvh385 import Bvh,R,np,smooth,unit,axis,deform,inv,length
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from types import SimpleNamespace
inputs={
 'b57Back':'dataset-1_walk-back_normal_001.bvh',
 'b57Left':'dataset-2_walk-turn-left_normal_001.bvh',
 'b57Right':'dataset-2_walk-turn-right_normal_001.bvh',
 'b57Soft':'dataset-2_walk_feminine_001.bvh',
 'b57Young':'dataset-2_walk_youthful_001.bvh',
 'b57Normal':'dataset-2_walk_normal_001.bvh',
}
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
solver=base.parent/'V56.1/Tools/stride56.py'
rigfile=solver.with_name('rig.npz')
assert sha(solver)=='acd1604dce0b3639aada62b4eca682d07e3db9f8b163b10bdfa27adfc1578a23'
# Run only the frozen numerical kernel. No loading or saving via R1.
text=solver.read_text('utf8')
kernel=compile(text[text.index('n=len(p);'):text.index('np.savez_compressed(')],str(solver),'exec')
def prepare(stream):
 p,m=stream.resample(0,stream.count-1,24)
 conv=np.array([[1.,0,0],[0,0,-1.],[0,1.,0]])
 p=p@conv.T*.01
 m=conv@m
 idx=stream.idx.copy()
 calibration={}
 for s,side in zip('LR',('Left','Right')):
  for dst,key in [('UpLeg','UpperLeg'),('Leg','LowerLeg'),('Foot','Foot'),('Arm','UpperArm'),('ForeArm','LowerArm'),('Hand','Hand')]:
   idx[side+dst]=idx[key+'_'+s]
  # Rotate the horizontal, weighted-foot direction into bone coordinates.
  # The measured metatarsal marker alone can point vertically during toe-off.
  foot=p[:,idx[side+'Foot']];toe=p[:,idx['Toes_'+s]]
  speed=length(np.gradient(foot,axis=0))*24
  w=speed<=np.percentile(speed,20)
  r=m[:,idx[side+'Foot']]
  flat=unit((toe-foot)[w]*[1,1,0])
  x=unit(np.median(deform(inv(r[w]),flat),axis=0))
  f=deform(r,x)
  z=np.median(foot[w,2])
  # Virtual heel and forefoot markers, referenced to the quiet support plane.
  # Contact heights relative to the floor are separate from upper foot rotation.
  centre=foot.copy();centre[:,2]-=z
  span=np.median(length(toe-foot))
  for label,scale in [('SoleToe_Estimated',.88),('SoleHeel_Estimated',-.35)]:
   mark=centre+scale*span*f
   idx[side+label]=p.shape[1]
   p=np.concatenate((p,mark[:,None]),axis=1)
  calibration[s]=dict(ankle_height_m=float(z),flat_foot_direction_local=x.tolist(),metatarsal_m=float(span),weighted_samples=int(w.sum()))
 # R1 derives horizontal head heading from the first column after changing basis.
 # Bandai local Y is forward. Compose the native right-handed bases exactly once.
 q=np.array([[0.,1,0],[-1.,0,0],[0,0,1.]])
 m[:,idx['Head']]=q.T@m[:,idx['Head']]@q.T@q
 return p,m,SimpleNamespace(idx=idx,path=stream.path,sha=stream.sha),calibration
def main(take):
 file=inputs[take]
 s=Bvh(motion/'sources/bandai'/file)
 p,m,src,cal=prepare(s)
 env=dict(globals(),src=src,p=p,m=m,lo=0,hi=s.count-1,rig=np.load(rigfile))
 with contextlib.redirect_stdout(io.StringIO()):
  exec(kernel,env)
 stats=env['stats'];d=env['D']
 d['source_frames']=np.minimum(np.arange(len(p))/(24.*s.dt),s.count-1)
 dest=base/'Tools'/(take+'.npz')
 np.savez_compressed(dest,**d)
 stats.update(bvh_frames=s.count,source_dt_s=s.dt,source_coordinates='X left, Y up, Z forward, centimetres',calibration=cal,kernel_sha256=sha(solver),rig_sha256=sha(rigfile),npz_sha256=sha(dest),license='© 2022 Bandai Namco Research Inc., CC BY-NC 4.0',url='https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset',adaptation='Entire BVH, FK and SLERP to 24 Hz. Virtual sole markers measured from stationary ankle samples. Common R1 retarget, contact and two-link IK.')
 print(take,len(p),round(stats['path_m'],2),round(stats['end_yaw_deg'],1),[round(max(stats[k][metric] for k in 'LR'),3)for metric in ('ik_error_mm','slip_mm','knee_delta_deg','peak_foot_delta_deg')],round(d['root'][:,2].min(),3),stats['min_shoe_distance_mm'],flush=True)
 (base/'Audit'/(take+'.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':
 for name in (sys.argv[1:] or inputs):main(name)
