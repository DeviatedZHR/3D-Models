import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import test
from test import *
load();sc=setup('AR2');m=test.meshdata(sc);D={}
for o in sc.objects:
 if o.type!='MESH':continue
 n=test.getid(o)
 p,f=m[n];p=p*[1000,-1000,1000]
 if n not in ['0972','Dress','0940','0937','Metal','0943','Pin','Seat','0948','0949','0950']:continue
 D['p'+n]=p;D['f'+n]=f
 if n in ['0972','Dress','0940','0937','0943']:
  q=c.xyz(o);D['q'+n]=q;D['desired'+n]=c.profile(q,n,3)
  if n=="0943":c.shift(o,np.arange(len(q))*.5)
bpy.context.view_layer.update()
for n,(p,f) in test.meshdata(sc).items():
 if 'q'+n not in D:continue
 e=p*[1000,-1000,1000]-D['p'+n]
 print('different',n,(abs(e)>.001).sum(0),np.min(abs(D['q'+n][abs(e[:,1])>.001,0]),initial=999))
 D['blended'+n]=e[:,1]*2;print('gains',abs(e[:,1]*2-np.round(e[:,1]*2)).max(),len(e),e[:2],np.sum(e[:,1]>.2))
for o in sc.objects:
 if o.type!='MESH':continue
 n=test.getid(o)
 if n not in ['0937','0940']:continue
 alt=[];p=D['p'+n]
 for poly in o.data.polygons:
  ids=list(poly.vertices)
  if len(ids)==4 and abs(p[ids].mean(0)[0])<89 and p[ids].mean(0)[2]>1240 and p[ids].mean(0)[2]<1375 and p[ids].mean(0)[1]>35:
   for j in range(4):alt.append(ids[:j]+ids[j+1:])
 D[n+'alt']=np.array(alt)
np.savez(here/'base.npz',**D)

