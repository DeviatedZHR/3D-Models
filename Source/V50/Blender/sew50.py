"""V50. Geometry Nodes make the post-skin stitch exact for every timeline and subframe."""
from common49 import *
import pack48 as pack
extras={943:'35 · 肩缝 · 肩袖与开襟内侧衔接',974:'50 · 左右袖山弧形贴边',975:'50 · 立领接腰与高腰内搭'}
def part(s,role,k):
 n='Game_%04d'%k
 return s.objects[n if role=='game' else extras[k] if k in extras else names[n]]
def append_stitch(o,source,ind):
 ix='pin50_'+str(len(o.modifiers))
 o.data.attributes.new(ix,'INT','POINT').data.foreach_set('value',np.asarray(ind,dtype='i')+1)
 g=bpy.data.node_groups.new('50 · 活缝 | '+o.name+' ← '+source.name,'GeometryNodeTree');g.is_modifier=True
 for io in ('OUTPUT','INPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def new(t,x,y):
  n=g.nodes.new(t);n.location=(x,y);return n
 a=new('NodeGroupInput',-60,360)
 h=new('GeometryNodeObjectInfo',-550,80);h.inputs['Object'].default_value=source;h.transform_space='RELATIVE'
 j=new('GeometryNodeInputNamedAttribute',-560,-230);j.data_type='INT';j.inputs['Name'].default_value=ix
 v=new('GeometryNodeInputPosition',-320,100)
 minus=new('ShaderNodeMath',-310,-245);minus.operation='SUBTRACT';minus.inputs[1].default_value=1.
 n=new('GeometryNodeSampleIndex',-70,30);n.data_type='FLOAT_VECTOR';n.domain='POINT'
 b=new('GeometryNodeSetPosition',200,330);out=new('NodeGroupOutput',460,330)
 for x,y in [(h.outputs['Geometry'],n.inputs['Geometry']),(v.outputs[0],n.inputs['Value']),(j.outputs['Attribute'],minus.inputs[0]),(minus.outputs[0],n.inputs['Index']),(j.outputs['Attribute'],b.inputs['Selection']),(n.outputs['Value'],b.inputs['Position']),(a.outputs[0],b.inputs['Geometry']),(b.outputs[0],out.inputs[0])]:g.links.new(x,y)
 m=o.modifiers.new('50 · 缝合 | '+source.name,'NODES');m.node_group=g
def toggle(o,mod,c,native):
 for key in ('show_viewport','show_render'):
  pack.bind(mod,key,c,pack.GW)
  f=next(v for v in o.animation_data.drivers if v.data_path==mod.path_from_id(key))
  f.driver.type='SCRIPTED';f.driver.expression='strength < 0.5' if native else 'strength >= 0.5'
def mount(o,s,role):
 arm=s.objects['Keystone' if role=='game' else 'RIG_FEMEND']
 m=o.modifiers.new('50 · 服装蒙皮','ARMATURE');m.object=arm
 if role=='master':
  toggle(o,m,s.objects[ctrl],True)
  m=o.modifiers.new('50 · 156 骨参考','ARMATURE');m.object=s.objects['47 · 运行姿态参考 156']
  toggle(o,m,s.objects[ctrl],False)
 else:o.parent=arm
def fit_strip(s,role):
 # The V49 master had no alignment target for 0943. Load only its game mesh and
 # key datablock. The bank remains unloaded until a preview is assembled.
 if role=='game':return
 with bpy.data.libraries.load(str(models/'game.blend'),link=False)as (src,dst):dst.meshes=[next(n for n in src.meshes if n.startswith('V35 · 回接肩缝'))]
 src=bpy.data.objects.new('50 · 运行索引 · Game_0943',dst.meshes[0])
 src.data.materials.clear()
 group=read(rig/'strip50-groups.json')
 for n in group:src.vertex_groups.new(name=n)
 src.modifiers.new('Skin','ARMATURE').object=s.objects['47 · 运行姿态参考 156']
 o=part(s,role,943);append_stitch(o,src,np.arange(208))
 m=o.modifiers[-1];m.name='50 · 接条运行对齐';toggle(o,m,s.objects[ctrl],False)
def sync_action(s,role):
 if role=='game':return
 game=read(motion/'game-bindings.json')
 item=next(row for row in game['bindings'] if '回接肩缝' in row['action'])
 with bpy.data.libraries.load(str(motion/'game-actions.blend'),link=False)as (src,dst):dst.actions=[item['action']]
 action=dst.actions[0];ad=bpy.data.objects['50 · 运行索引 · Game_0943'].data.shape_keys.animation_data_create()
 ad.action=action;ad.action_slot=next(sl for sl in action.slots if sl.identifier==item['slot'])
def install(s,role,frames,cache):
 o=part(s,role,975);c=s.objects[ctrl];blocks=[];labels=[]
 with np.load(root/'Lining/lining.npz') as u:ix=u['body_index'];w=u['body_weight']
 for clip,ts in frames.items():
  with np.load(cache/'Anatomy/Delta'/(clip+'.npz')) as u:
   lookup=np.full(max(np.max(ix),np.max(u['body_idx']))+1,-1,'i')
   lookup[u['body_idx']]=np.arange(len(u['body_idx']));remap=lookup[ix]
   d=u['body']
  block=np.zeros((len(ts),len(w),3),'f')
  for i in range(3):
   cols=np.flatnonzero((remap[:,i]>=0)&(w[:,i]!=0))
   block[:,cols]+=d[:,remap[cols,i]]*w[cols,i,None]
  if clip=='legacy':
   with np.load(root/'Lining/fit50.npz') as ft:block[:,ft['ids']]+=ft['dx']
  use=np.where(np.any(block!=0,axis=(0,2)))[0]
  if len(use):blocks.append((use,block[:,use]));labels.extend(ts)
 if blocks:pack.direct(o,c,'03 · 关节平滑与接触','Game_0975',np.array(labels),blocks)
 # Hard seam constraints are evaluated after all shape, pose and collision modifiers.
 for k in [937,938,939,940,975]:
  ob=part(s,role,k)
  for mod in list(ob.modifiers):
   if mod.name.startswith('50 · 缝合'):ob.modifiers.move(ob.modifiers.find(mod.name),len(ob.modifiers)-1)

