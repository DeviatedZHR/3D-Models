from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def pos(v):return tuple(round(q,4) for q in v)
rig=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)>300)
ks=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)<300)
print('rig',rig.matrix_world,'ks',ks.matrix_world)
for o in (rig,ks):
 print('rig',o.name,[b.name for b in o.pose.bones][:100])
for b in rig.pose.bones:
 if (b.name.startswith('右') and len(b.name)<6) or b.name in ['上半身','上半身1','上半身2','首','頭','全ての親']:
  print('B',b.name,b.parent.name if b.parent else '-',pos(b.bone.head_local),pos(b.head),pos(b.rotation_quaternion),b.bone.use_inherit_rotation,[(c.type,c.influence) for c in b.constraints])
for o in s.objects:
 if o.type=='MESH' and not o.hide_render and o.name.startswith(('K2 / 09','K2 / 0010','K2 / 0538')):
  print('M',o.name,[a.object.name for a in o.modifiers if a.type=='ARMATURE'],[v.name for v in o.vertex_groups][:14])
for fr in [0,37,68,85,100,115,171,225]:
 s.frame_set(fr);print('pose',fr,[(b.name,pos(b.head),pos(b.rotation_quaternion)) for b in (rig.pose.bones[n] for n in ['右肩','右腕','右腕捩','右ひじ','右手捩','右手首','右中指１','右中指３'])])
s.frame_set(171)
print('actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions if a.name.startswith(('V53','K2','31','V54'))])
