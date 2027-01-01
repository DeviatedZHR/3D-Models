from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
s,o,src=get15('C1')
s.frame_set(16,subframe=.625);dg=C.evaluated_depsgraph_get()
pt=np.array([119.59427,33.97893,1388.55283])
a,b=np.radians([-45,25])
D=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
for n,x in o.items():
 if x.type!='MESH' or x.hide_render:continue
 p,t=geom(x,dg)
 if not len(p):continue
 h=p-pt;f=h@D;dx=np.linalg.norm(h-f[:,None]*D,axis=-1)
 if dx[f>=-1].min(initial=1e5)>11:continue
 print(n,x.name,'closest',np.round(p[dx.argmin()],2),np.round(np.sort(dx[f>=-1])[:4],3),len(x.data.vertices),len(p))
 if n in ('0940','0972','Dress','0943','0937','0938','0939'):
  if n=='0940':p,t,_=indexed(x,dg)
  np.savez(temp/('ap'+n+'.npz'),p=p,t=t)
 else:np.savez(temp/('ap'+n+'.npz'),p=p,t=t)
print('coat',len(o['0940'].data.vertices),[m.name for m in o['0940'].modifiers])
print('surface',len(o['Dress'].data.vertices),[m.name for m in o['Dress'].modifiers])
