from pathlib import Path
import sys,os
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'Tools'),str(P.parent/'V53.10/Tools')]
from base5310 import *
U=P/'Temp'

from cloth538 import attr
import skirt6,body5311
s,o,src=begin(p10,'X1')
body5311.apply(s,o,src)
skirt6.apply(s,o,src)
activate(s,160)
pp,tt,mp=indexed(o['Dress'],C.evaluated_depsgraph_get())
print('lens',len(o['Dress'].data.vertices),pp.shape,np.unique(mp).size,mp[:7],flush=True)
a=np.zeros(len(o['Dress'].data.vertices))
fl=[150,154,157,160,162]
for i in range(9):
 errs=[]
 for f in fl:
  activate(s,f);dg=C.evaluated_depsgraph_get()
  p,t=geom(o['Dress'],dg)
  z=selfcheck(tree(p,t),t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
   if len(z):errs.extend(t[z].ravel().tolist())
 print(i,'count',len(errs)//6,'ids',len(set(errs)),flush=True)
 if not len(errs):
  if len(fl)>6:break
  fl=range(143,170);continue
 ids=np.unique(errs)
 q=pp[ids];print(q.min(0).round(),q.max(0).round(),flush=True)
 for u in q:
  d2=np.sum((pp-u)**2,1)
  np.maximum.at(a,mp,np.exp(-d2/1450))
 np.save(Path(__file__).resolve().parent/'skirtRelief.npy',a)
 attr(o['Dress'],'v5311_skirt_relief',a);o['Dress'].update_tag();C.view_layer.update()

