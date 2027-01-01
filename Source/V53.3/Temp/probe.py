import bpy,numpy as np
import sys
sys.path.insert(0,'D:/model/V53.3/Tools')
from core533 import *
sc=source()['R1'];activate(sc,0);ob=ids(sc)
for n in ['0972','0937','0938','0940','0000','0958','Dress','0943','0954','0974','0959']:
 o=ob[n];d=o.data;sk=d.shape_keys
 print(n,'mods',[(m.type,m.name)for m in o.modifiers],d.has_custom_normals,'smooth',sum(int(p.use_smooth) for p in d.polygons),len(d.polygons),len(d.uv_layers),[x.name for x in d.materials])
 if sk:print('keys',len(sk.key_blocks),[k.name for k in sk.key_blocks][:10])
 if n in ('0937','0940','Dress'):
  m=d.materials[0];print(m.name,[(v.type,v.name)for v in m.node_tree.nodes if v.type in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','TEX_IMAGE','NORMAL_MAP')])

