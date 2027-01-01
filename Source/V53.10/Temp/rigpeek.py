import sys,os,pathlib,json,hashlib
import numpy as np,bpy
R=pathlib.Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(P/'V53.9/Tools')]
from base539 import begin,p9,activate,C
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
path=pathlib.Path(args[0]).resolve() if args else p9
tag=args[1] if args else 'W2'
sc,oo,src=begin(path,tag)
arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')

print('MP',src['body_map537'])
for g in arm.data.bones:
 print(g.name, g.use_deform, np.round(np.array(g.head_local)*1000,1),g.parent and g.parent.name)
for n in ('0972','Dress','0940','0939','0937','0959','0960','0965','0966','0973'):
 o=oo[n];gs=[g.name for g in o.vertex_groups]
 print(n,len(o.data.vertices),[(m.name,m.type,getattr(m,'vertex_group',''),getattr(m,'use_deform_preserve_volume',''))for m in o.modifiers],[(v.name,len(v.data))for v in o.data.attributes if '53'in v.name])
 if n!='0972':continue
 print(gs)
 print('active',[(gs[i],int(k))for i,k in enumerate(np.bincount([g.group for v in o.data.vertices for g in v.groups if g.weight>.001])) if k])
print('objects',[(n,len(o.data.vertices)) for n,o in oo.items()])
