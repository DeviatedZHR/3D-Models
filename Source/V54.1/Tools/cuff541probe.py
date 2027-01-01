from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from base541 import *
s,o=load541('B1',out);T=ROOT541/'Temp'
ids='0938 0939 0941 0942 0955 0956'.split();D={}
for i in [171,37,130,150]:
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 for k,n in o.items():
  if n.type!='MESH' or n.hide_render:continue
  if i!=171 and k not in ids:continue
  v,t=b16.geom(n,dg)
  if i==171 and (k in ids or (len(v) and v[:,2].min()<1100 and v[:,2].max()>910 and np.abs(v[:,0]).max()>265)):
   print(k,len(n.data.vertices),len(v),len(t),v.min(0).round().astype(int),v.max(0).round().astype(int),flush=True)
   if k in ids:print(k,n.name,len(n.data.loops),len(n.evaluated_get(dg).data.loops),n.data.shape_keys,[(m.type,m.name,m.show_viewport)for m in n.modifiers],flush=True)
   D[k+'F']=t;D[k+'R']=np.array([q.co[:]for q in n.data.vertices])*1000
  if k+'F'in D:D[k+str(i)]=v
np.savez(T/'cuffProbe.npz',**D)
