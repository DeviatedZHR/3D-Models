import sys,bpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make47 import *
def weights(o):
 val=np.zeros((len(o.data.vertices),156))
 tab={b['name']:i for i,b in enumerate(rig)}
 for v in o.data.vertices:
  for g in v.groups:
   t=o.vertex_groups[g.group].name
   if t in tab:val[v.index,tab[t]]=g.weight
 return val
D={}
for game,tag in [(True,'游戏运行版'),(False,'制作母版')]:
 bpy.ops.wm.open_mainfile(filepath=str(next(root.glob('*'+tag+'.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 for k,v in names.items():
  o=s.objects[k if game else v]
  w=weights(o)
  if game:D[k]=w
  print('probe',k,len(w),0 if game else np.max(abs(w-D[k])),len(o.vertex_groups),[q.name for q in o.modifiers],flush=True)

