from pathlib import Path
import sys
sys.dont_write_bytecode=True
D4=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D4.parent/'V52.3/Tools'))
from studio import *
openfile(dst)
for key in ['AG2','RG2']:
 sc=B.scenes[names[key]]
 dat=meshdata(sc);np.savez(D4/'Temp'/(key+'.npz'),**{n+u:v for n,(p,f) in dat.items() for u,v in [('p',p*1000),('f',f)]})
 for o in sc.objects:
  if o.type!='MESH':continue
  n=getid(o);q=dat[n][0]*1000
  if not ((abs(q[:,0])<180)&(q[:,2]>930)&(q[:,2]<1410)&(q[:,1]<-45)).any():continue
  print(key,n,o.name,len(q),q.min(0).round(2),q.max(0).round(2),[m.name for m in o.data.materials])
  if n in ['0957','0948','0949','0950','0956']:print(o.matrix_world,[(x.type,x.name)for x in o.modifiers],[(g.name)for g in o.vertex_groups if any(g.index==k.group for v in list(o.data.vertices)[::30] for k in v.groups)])
 for l in sc.objects:
  if l.type=='LIGHT':print(l.name,l.data.type,l.data.energy,l.matrix_world.translation[:])


