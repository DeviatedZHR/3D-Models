"""Playback binding. Sample the live runtime skin by ID, just before P1 postskin offsets."""
import bpy,sys,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make47 import *
def attach(o,source,c):
 g=bpy.data.node_groups.new('47 · 同索引运行蒙皮 · '+source.name,'GeometryNodeTree');g.is_modifier=True
 for io in ['OUTPUT','INPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(key,x,y):
  n=g.nodes.new(key);n.location=(x,y);return n
 a=node('NodeGroupInput',-100,300)
 b=node('GeometryNodeObjectInfo',-450,70);b.inputs['Object'].default_value=source;b.transform_space='ORIGINAL'
 v=node('GeometryNodeInputPosition',-450,-180)
 j=node('GeometryNodeInputIndex',-450,-295)
 n=node('GeometryNodeSampleIndex',-100,50);n.data_type='FLOAT_VECTOR';n.domain='POINT'
 q=node('GeometryNodeSetPosition',200,230)
 out=node('NodeGroupOutput',480,230)
 for x,y in [(b.outputs['Geometry'],n.inputs['Geometry']),(j.outputs[0],n.inputs['Index']),(v.outputs[0],n.inputs['Value']),(a.outputs[0],q.inputs['Geometry']),(n.outputs['Value'],q.inputs['Position']),(q.outputs[0],out.inputs[0])]:g.links.new(x,y)
 m=o.modifiers.new('47 · 00 · 运行蒙皮对齐','NODES');m.node_group=g
 target=min([i for i,mod in enumerate(o.modifiers) if mod.name.startswith(('47 · 01','47 · 02'))]+[len(o.modifiers)-1])
 o.modifiers.move(len(o.modifiers)-1,target)
 for key in ('show_viewport','show_render'):pack.bind(m,key,c,pack.GW)
def sync():
 path=next(root.glob('*V47-游戏运行版.blend'))
 dest=next(root.glob('*V47-制作母版.blend'))
 data=json.loads((p/'built47_master.json').read_bytes())
 assert digest(dest)==data['sha256'] and 'alignment' not in data
 bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
 c=s.objects[pack.CONTROL];rig2=s.objects['47 · 运行姿态参考 156']
 with bpy.data.libraries.load(str(path),link=False) as (src,dst):dst.objects=list(names)
 rows={}
 for k,source in zip(names,dst.objects):
  o=s.objects[names[k]]
  assert len(o.data.vertices)==len(source.data.vertices) and np.allclose(o.matrix_world,np.eye(4),atol=1e-6)
  for m in list(o.modifiers):
   if m.name.startswith('45 · 00'):
    g=m.node_group;o.modifiers.remove(m)
    if g.users==0:bpy.data.node_groups.remove(g)
  source.name='47 · 运行索引 · '+k
  source.data.materials.clear()
  source.parent=None;source.matrix_world.identity()
  for m in list(source.modifiers):
   if m.name.startswith(('47 · 01','47 · 02')):source.modifiers.remove(m)
   elif m.type=='ARMATURE':m.object=rig2
  rows[k]=[len(o.data.vertices),[m.name for m in source.modifiers]]
  attach(o,source,c)
 s.frame_set(2180);bpy.context.view_layer.update()
 data['alignment']=rows
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 data['sha256']=digest(dest);data['bytes']=dest.stat().st_size
 (p/'built47_master.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 print('aligned',len(rows),data['bytes'],flush=True)
if __name__=='__main__':sync()
