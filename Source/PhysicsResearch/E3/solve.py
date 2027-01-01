"""E3 short trials. The selected core and context are saved separately from the inputs."""
from arm import *
def run(dest):
 out=P/dest
 assert out.parent==P
 out.mkdir()
 start=time.perf_counter();frozen=refs();rows=[];timings=[]
 # Process the deepest example first. The solver is identical across clips.
 for c in ['rise','seat','wrist']:
  X=[];Z=[];Q=[];Q0=[]
  for lo,hi,phase in windows[c]:
   now=time.perf_counter();f=span(lo,hi);a=motion(c)[f-1]
   x=body(a);obs=[obstacle(y)for y in x]
   y=a.copy();p=a.copy();q=[];q0=[]
   for side in (0,1):
    u=Arm(a,side,x,obs,phase)
    pilot,opt,name,scores=u.optimize()
    y=retarget(y,opt,side);p=retarget(p,pilot,side)
    q.append(opt);q0.append(pilot)
    timings.append(dict(clip=c,from_frame=lo,side=side,phase=phase,chosen=name,merits=scores))
   elapsed=time.perf_counter()-now
   for s,z in enumerate([a,p,y]):
    xyz=body(z);targets=[obstacle(v) for v in xyz]
    for side in (0,1):
     j=41+27*side;d=query_seq(targets,xyz[:,fingers(side)])[:,:,0].min(1)
     ids=slice(margin,-margin)
     error=norm(z[:,j,4:]-a[:,j,4:],axis=1)*1e3
     for ii in range(margin,len(f)-margin):
      rows.append(dict(clip=c,frame=f[ii],side='LR'[side],phase=phase,mode=['A','N','B'][s],min_gap_mm=d[ii],wrist_mm=error[ii],time_s=elapsed))
     print(c,lo,side,'ANB'[s],np.round([d[len(f)//2],min(d[ids]),max(d[ids]),max(error[ids])],2),flush=True)
   X.append(y);Z.append(p);Q.append(q);Q0.append(q0)
  np.savez_compressed(out/(c+'.npz'),padded=np.stack(X),normal=np.stack(Z),angles=np.stack(Q),normal_angles=np.stack(Q0))
 assert frozen==refs()
 table(out/'ik.csv',rows)
 log(out/'ik.json',dict(windows=windows,padding=margin,elapsed_s=time.perf_counter()-start,details=timings,sha={f.name:sha(f) for f in [P/'arm.py',P/'lab.py',P/'solve.py']},machine=[sys.version,np.__version__,scipy.__version__,numba.__version__],packages={k:bool(importlib.util.find_spec(k)) for k in ['pymomentum','mink','mujoco','qpsolvers']}))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'ik')

