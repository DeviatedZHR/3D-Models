from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import *
tag=sys.argv[sys.argv.index('--')+1]
folder=ROOT541/'Temp';s,o=load541(tag,out);prep(s)
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for f in (171,37,130,160):
 b16.activate(s,f);dg=C.evaluated_depsgraph_get()
 for k in ('0941','0942'):
  if f!=171 and k=='0942':continue
  p,_=b16.geom(o[k],dg);v=p.mean(0)
  sleeve=o['0938' if k=='0941' else '0939']
  u,_=b16.geom(sleeve,dg);ll=np.linalg.norm(u-v,axis=-1)
  a=u[(ll>92)&(ll<141)].mean(0)-v
  a=a/np.linalg.norm(a)
  yaw=np.rad2deg(np.arctan2(a[0],-a[1]));pitch=np.rad2deg(np.arcsin(a[2]))
  print('axis',k,f,yaw,pitch,flush=True)
  if f==171:
   angles=[(j,q)for j in (30,85,130)for q in (45,76)] if k=='0941' else [(-70,63),(-20,58)]
  elif f==37:angles=[(60,-50),(90,-55),(160,-58)]
  elif f==130:angles=[(0,28),(100,32),(120,-12)]
  else:angles=[(65,46),(95,32)]
  for ix,(ang,phi) in enumerate(angles):
   shot(s,folder/f'{tag}optic-{f}-{k}-{ix}.webp',f,ang,v,230,(376,326),6,phi)
for j,(ang,pitch)in enumerate(((0,-7),(0,-15),(12,-15),(-20,-15))):
 shot(s,folder/f'{tag}optic-leg-{j}.webp',171,ang,(0,0,731),518,(540,441),7,pitch)
s.render.use_persistent_data=False

