from pathlib import Path
import sys,bpy,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
s,o=load541('B1',out);d={};p={}
for frame in dict.fromkeys([171,37,130,150,160,0,*range(172)]):
 s.frame_set(frame);dg=C.evaluated_depsgraph_get()
 for k,b in o.items():
  if b.type!='MESH':continue
  if frame!=171 and k not in ('0937','0940','0943','Facing','Dress','0972','0938','0939'):continue
  v,f=b16.geom(b,dg)
  if frame==171:
   if len(v)==0:continue
   print(k,b.name,len(b.data.vertices),len(v),len(f),v.min(0).round(),v.max(0).round(),[x.type for x in b.modifiers],flush=True)
   d[k+'f']=f;d[k+'v']=v
   ev=b.evaluated_get(dg)
   if len(b.data.loops)==len(ev.data.loops):
    ix=np.zeros(len(b.data.vertices),int)
    ix[[u.vertex_index for u in b.data.loops]]=[u.vertex_index for u in ev.data.loops]
    d[k+'m']=ix
  if k not in ('0937','0940','0943','Facing','Dress','0972','0938','0939'):continue
  if frame==171:p[k]=np.empty((172,*v.shape),'f')
  p[k][frame]=v
 if frame==171:np.savez(T/'hoodGeo.npz',**d)
 if frame==0:np.savez(T/'hoodFew.npz',**{k:v[[171,37,130,150,160,0]]for k,v in p.items()})
np.savez(T/'hoodAnim.npz',**p)
