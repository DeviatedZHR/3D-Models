import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent/'V53.16/Tools'))
from b16 import *
s,o,_=get16('D1');activate(s,171)
for k in ['0940','Dress']:
 m=o[k].data
 print(k,[x.name for x in m.materials],len(m.materials),[x.name for x in m.uv_layers])
 for mat in m.materials:
  for n in mat.node_tree.nodes:
   if n.type in ['BSDF_PRINCIPLED','NORMAL_MAP','BUMP','EMISSION','BSDF_DIFFUSE','UVMAP','TEX_IMAGE','OUTPUT_MATERIAL','GROUP','MIX_SHADER','SHADER_TO_RGB']:
    print(n.name,n.type,'uv',getattr(n,'uv_map',''),[(a.name,(a.links[0].from_node.name if a.links else str(getattr(a,'default_value','')))) for a in n.inputs if a.is_linked or a.name in ('Base Color','Roughness','Normal','Strength','Color','Specular IOR Level')])
  print('all',[(n.name,n.type)for n in mat.node_tree.nodes])
print('scene',s.name,s.render.engine)

