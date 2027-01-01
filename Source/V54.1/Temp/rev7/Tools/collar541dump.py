from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
here541=Path(__file__).resolve().parents[1];temp541=here541/'Temp'
sys.path.insert(0,str(here541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(here541/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((here541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='A1')
b16.activate(s,171)
o=b16.ids(s)
dg=bpy.context.evaluated_depsgraph_get()

d={}
keys=[]
for n,x in o.items():
 if x.type!='MESH' or x.hide_render:continue
 p,f=b16.geom(x,dg)
 if not len(p):continue
 if p[:,2].min()>1430 or p[:,2].max()<1220 or np.abs(p[:,0]).min()>210:continue
 keys.append(n)
 print(n,x.name,'count',len(p),len(x.data.vertices),len(f),'min',p.min(0).astype(int),'max',p.max(0).astype(int))
 d[n+'_p']=p;d[n+'_f']=f
 if n in ('Facing','0940','0937','0943','0938','0939'):
  print('mods',[(j,m.name,m.type)for j,m in enumerate(x.modifiers)])
  print('atts',[(a.name,a.data_type)for a in x.data.attributes if a.domain=='POINT'])
  for a in x.data.attributes:
   if a.domain=='POINT' and a.data_type in ('INT','FLOAT','FLOAT_VECTOR'):
    d[n+'_a'+a.name]=np.array([v.value if a.data_type!='FLOAT_VECTOR'else v.vector[:]for v in a.data])
np.savez(temp541/'collar0.npz',**d)
print('done',keys,flush=True)

