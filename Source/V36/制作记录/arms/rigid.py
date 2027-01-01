"""V36 optional rigid deform followers. No edits to previous weights or drivers."""
import bpy
def make_rigid(s,names):
 rig=s.objects['RIG_FEMEND']
 names=list(dict.fromkeys(names))
 result={k:'V36-Rigid-'+k.removeprefix('DEF-') for k in names}
 remaining=[k for k in names if result[k] not in rig.data.bones]
 if not remaining:return result
 assert rig.data.users==1 and len(rig.users_scene)==1, (rig.data.users,len(rig.users_scene))
 assert bpy.context.mode=='OBJECT'
 vl=bpy.context.view_layer
 was=vl.objects.active;selection=list(bpy.context.selected_objects)
 hide=rig.hide_get();hidden=rig.hide_viewport;lock=rig.hide_select
 rig.hide_viewport=False;rig.hide_select=False;rig.hide_set(False)
 for x in selection:x.select_set(False)
 rig.select_set(True);vl.objects.active=rig
 collection=rig.data.collections.get('V36 · 刚性跟随') or rig.data.collections.new('V36 · 刚性跟随')
 try:
  bpy.ops.object.mode_set(mode='EDIT')
  B=rig.data.edit_bones
  for k in remaining:
   a=B[k];q=B.new(result[k]);q.head=a.head;q.tail=a.tail;q.roll=a.roll
   q.parent=a;q.use_connect=False;q.inherit_scale='NONE';q.use_deform=True
   q.bbone_segments=1
   collection.assign(q)
 finally:
  if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
  rig.select_set(False)
  for x in selection:x.select_set(True)
  vl.objects.active=was;rig.hide_set(hide);rig.hide_viewport=hidden;rig.hide_select=lock
 for k in remaining:
  q=rig.data.bones[result[k]]
  assert q.bbone_segments==1 and q.use_deform
  q.hide=True
 vl.update()
 return result
def rigids(s):
 return make_rigid(s,['DEF-'+stem+'.'+side for stem in ['Forearm_2','UpperArm_1'] for side in 'LR'])

