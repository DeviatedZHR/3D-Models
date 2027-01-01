"""Drive the upstream NeDO v1.7.0 Blender engine, no user preferences or autoexec."""
import sys,time,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent/'Temp'
sys.path.insert(0,str(T))
from nedo_sim.core import *
def simulate(name,start=130,end=171,sub=4,guide=0.,warm=4,collider='col'):
 start,end,sub,guide,warm=int(start),int(end),int(sub),float(guide),int(warm)
 net=LearnedOptimizer(*load_weights(checkpoint='2026-12-28'))
 cfg=SimConfig(dt=1/(24*sub),iterations=6,gravity_dir=(0.,0.,-1.),preserve_rest_angles=True,enable_joint_body_dat=True,enable_self_collision=True,enable_dat=True,cloth_contact_radius=.002,body_contact_radius=.004,query_radius=.009,tri_ke=12,tri_ka=24,edge_ke=.00035,density=.12,attachment_stiffness=guide,use_native=True)
 keys=['0948','0950',collider]
 a=[dict(np.load(T/('pr_'+k+'.npz')))for k in keys]
 for x in a:x['p']*=.001
 tm=time.perf_counter()
 solvers=[];states=[]
 for x in a[:2]:
  model=build_cloth_model(x['p'][start].copy(),x['f'],x['pin'],preserve_rest_angles=True)
  sol=NedoSolver(model,net,cfg);solvers.append(sol);states.append(sol.create_state())
  x['ids']=np.nonzero(~x['pin'])[0].astype('i')
  assert sol._native is not None
 group=CoupledSolverGroup(solvers)
 out=[[],[]]
 print('backend',str(solvers[0]._native)[:160],flush=True)
 for i in range(start-warm,end+1):
  if i>start-warm:
   for j in range(1,sub+1):
    def lerp(x,v):return (x['p'][max(start,i-1)]*(1-v/sub)+x['p'][max(start,i)]*(v/sub)).astype('f')
    ctrl=[]
    for x in a[:2]:
     y=lerp(x,j)
     kw=dict(attachment_ids=x['ids'],attachment_targets=y[x['ids']]) if guide else {}
     ctrl.append(SimControl(pin_targets=y[x['pin']],**kw))
    group.step(states,ctrl,cfg,body_mesh=(lerp(a[2],j-1),lerp(a[2],j),a[2]['f']))
  if i>=start:
   for st,b in zip(states,out):
    assert np.isfinite(st.positions).all()
    b.append(st.positions.copy()*1000.)
   if i%5==0 or i==end:
    print(i,'elapsed',round(time.perf_counter()-tm,2),'maximum delta mm',*[round(float(np.linalg.norm(b[-1]-x['p'][i]*1000,axis=1).max()),2) for x,b in zip(a,out)],flush=True)
    np.savez(T/(name+'.npz'),**dict(zip(keys,out)),start=start,end=i,seconds=time.perf_counter()-tm,sub=sub,guide=guide,warm=warm,collider=collider)
if __name__=='__main__':simulate(*sys.argv[1:])