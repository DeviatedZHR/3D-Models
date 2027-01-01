from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
print('file',bpy.data.filepath,'fps',s.render.fps,s.frame_start,s.frame_end)
print('ext',[(x.name,x.filepath,x.users)for x in B.images if not x.packed_file and x.filepath][:20],list(bpy.utils.blend_paths(absolute=True,packed=False))[:6])
dg=C.evaluated_depsgraph_get()
for n,obj in o.items():
 if obj.type!='MESH' or obj.hide_render:continue
 v,f=b16.geom(obj,dg)
 if len(v)==0:continue
 if v[:,2].max()<1400 and (v[:,2].min()>960 or v[:,2].max()<700):continue
 print(n,obj.name,len(v),v.min(0).round().astype(int).tolist(),v.max(0).round().astype(int).tolist())
 if v[:,2].max()>1500 or n in ('0940','Dress'):
  a=collections.Counter()
  for x in obj.data.vertices:
   for g in x.groups:
    a[obj.vertex_groups[g.group].name]+=g.weight
  print('  mods',[(x.name,x.type) for x in obj.modifiers][:6],'weights',[(k,round(t,1))for k,t in a.most_common(15)])
  if obj.data.shape_keys:print('Keys',len(obj.data.shape_keys.key_blocks),[b.name for b in obj.data.shape_keys.key_blocks[:10]])
for a in s.objects:
 if a.type=='ARMATURE':
  print(a.name,len(a.pose.bones),[(b.name,b.parent.name if b.parent else '')for b in a.pose.bones if any(x in b.name.lower()for x in ['hair','head','skirt','cloth','coat','skrt'])][:36])
print('ACTION',[(a.name,a.frame_range[:]) for a in B.actions][:15])
