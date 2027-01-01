import bpy,mathutils,math
C=bpy.context
print(C.scene.name)
for a in C.screen.areas:
 if a.type=='VIEW_3D':
  r=a.spaces.active.region_3d
  print(r.view_distance,r.view_rotation[:],r.view_location[:])
  r.view_rotation=mathutils.Quaternion((1,0,0),math.pi/2)
  r.view_perspective='ORTHO'
  r.view_location=(0,0,0.855)
  r.view_distance=2.15
  r.update()
  a.tag_redraw()
  print(r.view_distance,r.view_rotation[:],r.view_location[:])
