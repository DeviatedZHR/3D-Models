from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
s.frame_set(27);dg=C.evaluated_depsgraph_get()
a=o['0943'];print('len',len(a.data.vertices))
q=b16.geom(a,dg)[0];p=b16.indexed(o['0940'],dg)[0]
print('coat',len(p),len(o['0940'].data.vertices))
for t in a.data.attributes:
 if t.domain=='POINT' and t.data_type in ['INT','FLOAT','BOOLEAN']:print(t.name,np.array([m.value for m in t.data][183:202],float).round(4))
for i in (184,185,190,191,192,193,196,197):
 ix=np.argsort(np.linalg.norm(p-q[i],axis=1))[:3];print(i,ix,p[ix].round(1))
c=o['0940']
np.savez(ROOT541/'Temp/collarseam.npz',q=q,p=p,r=np.array([v.co[:]for v in c.data.vertices])*1000)
