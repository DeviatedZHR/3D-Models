"""One-time migration from immutable V48. Run on a clean V49 branch only."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common49 import *
def extract(role):
 base=models/(role+'.blend');bank=motion/(role+'-actions.blend')
 if bank.exists() or base.exists():raise FileExistsError('Create a separate migration workspace.')
 for folder in (models,rig,motion,valid,temp):folder.mkdir(exist_ok=True,parents=True)
 p=next(source.glob('*V48-'+roles[role]+'.blend'))
 ref=read(source/'Studio/built48_{}.json'.format(role))
 sha=digest(p)
 if sha!=ref['sha256']:
  baseline=read(source/'Studio/sequence48.json')
  assert sha==baseline[roles[role]],'Unrecognized source .blend'
 scene=load(p)
 print('LOADED',role,p,flush=True)
 shots=meshshots(scene,[1,701,844,1301,1501,2180,2241,2451,3375,3480,3633])
 write(valid/(role+'-source-shots.json'),shots)
 scene.frame_set(1);bpy.context.view_layer.update()
 controls=scene.objects[ctrl]
 info=dict(role=role,source_sha256=sha,range=[scene.frame_start,scene.frame_end],
           frame=2180,control=dict(controls.items()),bindings=[],markers=[],tracks=ref['frames'])
 actions=set()
 for col in ['objects','shape_keys','materials','scenes','armatures','meshes','node_groups','cameras','lights','worlds','curves','collections']:
  for item in getattr(bpy.data,col):
   ad=getattr(item,'animation_data',None)
   if ad and ad.action:
    a=ad.action
    info['bindings'].append(dict(collection=col,owner=item.name,action=a.name,slot=ad.action_slot.identifier,slot_handle=ad.action_slot.handle,
                                blend=ad.action_blend_type,extrapolation=ad.action_extrapolation,influence=ad.action_influence))
    actions.add(a)
 assert len(info['bindings'])==(29 if role=='game' else 49)
 if role=='game':
  ad=scene.objects['Keystone'].animation_data
  curves=sorted((f.data_path,f.array_index)for l in ad.action.layers for t in l.strips for b in t.channelbags if b.slot_handle==ad.action_slot.handle for f in b.fcurves)
  write(rig/'game-channels.json',curves)
 bpy.data.libraries.write(str(bank),actions,fake_user=True,compress=True)
 info['bank_sha256']=digest(bank)
 for row in info['bindings']:
  owner=getattr(bpy.data,row['collection'])[row['owner']]
  owner.animation_data.action=None
 for a in actions:
  a.use_fake_user=False
  if a.users==0:bpy.data.actions.remove(a)
 print('EXTRACT',role,len(actions),'actions',bank.stat().st_size,flush=True)
 for m in list(scene.timeline_markers):
  info['markers'].append([m.name,m.frame,m.camera.name if m.camera else None])
  scene.timeline_markers.remove(m)
 count=0
 for obj in targets(scene,role):
  for m in list(obj.modifiers):
   if not m.name.startswith(('48 · 01','48 · 02','48 · 03')):continue
   group=m.node_group
   tables=[n.inputs['Object'].default_value for n in group.nodes if n.bl_idname=='GeometryNodeObjectInfo']
   obj.modifiers.remove(m)
   if group.users==0:bpy.data.node_groups.remove(group)
   for table in tables:
    if table and table.users==0:
     mesh=table.data;bpy.data.objects.remove(table)
     if not mesh.users:bpy.data.meshes.remove(mesh)
   count+=1
  for name in ('c4801','c4802','c4803'):
   a=obj.data.attributes.get(name)
   if a:obj.data.attributes.remove(a)
 assert count==28 and not node_tables(),(count,node_tables())
 info['removed_tables']=count
 for k in info['control']:controls[k]=0.
 scene.frame_start=1;scene.frame_end=1;scene.frame_set(1)
 for sc in bpy.data.scenes:
  if sc.name.startswith(('48.1','48.2')):sc.frame_start=1;sc.frame_end=1;sc.frame_set(1)
 bpy.context.view_layer.update()
 scene['V49Mode']='EDIT / external actions + 28 external tables'
 scene['GeneralMotion']='V49 静态编辑底版。动作在 Motion/Blender，姿态和接触缓存独立保存。'
 t=bpy.data.texts.new('00 · V49 编辑说明')
 t.write('基石少女 V49 · '+roles[role]+'\n当前是静态编辑底版，外部动作与动态修正均未安装。保留旧片专用 44 层、Fit、驱动和骨架。请另存工作副本后再微调。回放请运行 Blender/compose.py。前版说明只用于历史参考。\n')
 save(base)
 scene=load(base)
 assert not node_tables() and not any(getattr(bpy.data,r['collection'])[r['owner']].animation_data and getattr(bpy.data,r['collection'])[r['owner']].animation_data.action for r in info['bindings'])
 info['model_sha256']=digest(base)
 info['meshes']=meshes(scene,role)
 write(rig/(role+'-skeleton.json'),pose_signature(scene))
 write(motion/(role+'-bindings.json'),info)
 print('SPLIT',role,base.stat().st_size,bank.stat().st_size,flush=True)
if __name__=='__main__':
 for role in args() or ['game','master']:extract(role)
