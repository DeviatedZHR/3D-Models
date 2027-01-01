from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
for f in [354,4461,4507,4593,4738]:
 sample(f)
 # list near waist at back central region, torso coordinates under the motion
 rig=evaluate(ks)
 b=rig.pose.bones['DEF-Spine'] if 'DEF-Spine' in ks.pose.bones else rig.pose.bones['DEF-Hips']
 mw=(rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()).inverted()
 print(f,b.name)
 for ob in s.objects:
  if ob.hide_render or ob.type!='MESH' or not ob.name.startswith('K2 /'):continue
  o=evaluate(ob)
  m=o.data
  W=np.array(mw@o.matrix_world)
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
  v=v@W[:3,:3].T+W[:3,3]
  pts=v[(v[:,1]>.043)&(abs(v[:,0])<.12)&(v[:,2]>1.015)&(v[:,2]<1.15)]
  if len(pts)>0:
   print(ob.name,len(pts),np.round(pts.min(0),3),np.round(pts.max(0),3),len(v),[a.name for a in ob.data.materials if a][:2])
   if f==354:print('mods',[(m.name,m.type) for m in ob.modifiers])
