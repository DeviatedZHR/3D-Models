"""Headless PPF experiment. Use upstream's bundled Python and its self-contained CUDA runtime."""
import sys,time,os
from pathlib import Path
T=Path(__file__).resolve().parent/'Temp'
sys.path.insert(0,str(T/'ppf'))
import numpy as np
from frontend import App
def run(name='ppf01',start=130,end=171,collider='col',warm=4,pull=0.,offset=0.):
 start,end,warm,pull=int(start),int(end),int(warm),float(pull)
 app=App.create(name)
 keys=['in','out',collider]
 tm=time.perf_counter()
 a=[dict(np.load(T/('pr_'+k+'.npz'))) for k in keys]
 for k,x in zip(keys,a):
  x['p']=x['p'].astype('d')*.001
  app.asset.add.tri(k,x['p'][start],x['f'])
 scene=app.scene.create()
 for k,x in zip(keys,a):
  o=scene.add(k)
  if k!=collider:
   o.param.set('strain-limit',0.)
   if float(offset)>0:
    o.param.set('contact-offset',float(offset))
    o.param.set('contact-gap',.003)
   o.set_bend_rest_vert(x['p'][start])
   ids=np.flatnonzero(x['pin'])
  else:ids=np.arange(x['p'].shape[1])
  def move(ind,h):
   for j in range(start+1,end+1):
    h.move_to(x['p'][j,ind],(j-start-1+warm)/24.,(j-start+warm)/24.)
  move(ids,o.pin(ids.tolist()))
  if k!=collider and pull>0:
   ids=np.flatnonzero(~x['pin'])
   move(ids,o.pin(ids.tolist()).pull(pull))
 scene=scene.build()
 session=app.session.create(scene)
 session.param.set('dt',1/120.).set('fps',24).set('gravity',[0.,0.,-9.81]).set('frames',end-start+warm+1)
 session=session.build()
 print('output',session.output.path,flush=True)
 session.start(blocking=True)
 print('finished',session.finished(),flush=True)
 assert session.finished()
 n=len(a[0]['p'][0]);m=n+len(a[1]['p'][0])
 p0=np.concatenate([x['p'][start] for x in a]);v0=session.get.vertex(0)[0]
 print('initial check',p0.shape,v0.shape,np.max(abs(p0-v0)),flush=True)
 from scipy.spatial import cKDTree
 d,index=cKDTree(v0).query(p0[:m]);assert d.max()<1e-5 and len(np.unique(index))==m
 raw=np.array([session.get.vertex(i)[0][index] for i in range(warm,end-start+warm+1)])*1000.
 for x,b in zip(a,[raw[:,:n],raw[:,n:]]):
  err=np.linalg.norm(b[:,x['pin']]-x['p'][start:end+1,x['pin']]*1000,axis=2)
  print('pin error mm',np.percentile(err,[50,90,99,100]),flush=True)
 print('seconds',time.perf_counter()-tm)
 np.savez(T/'ppf'/(name+'.npz'),**{'in':raw[:,:n],'out':raw[:,n:]},start=start,end=end,seconds=time.perf_counter()-tm,pull=pull,warm=warm,offset=float(offset),collider=collider)
if __name__=='__main__':run(*sys.argv[1:])