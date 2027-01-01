from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'

dg=C.evaluated_depsgraph_get()
data={}
for k in sorted(o):
 ob=o[k]
 if ob.type!='MESH' or ob.hide_render:continue
 try:v,f=b16.geom(ob,dg)
 except:continue
 if len(v)==0:continue
 lo,hi=v.min(0),v.max(0)
 if np.max(abs(v[:,0]))>185 and lo[2]<1090 and hi[2]>820:
  print(k,len(v),len(f),lo.round(2),hi.round(2),[m.name for m in ob.data.materials if m],len(ob.modifiers),flush=True)
  data[k]=v;data[k+'f']=f
np.savez(T/'wireBase.npz',**data)

