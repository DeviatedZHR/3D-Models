import bpy,mathutils,math
c=bpy.context
old=c.window.scene
cases=[('foldall','斜前坐姿'),('foldbody','髋前灰模'),('foldmid','屈髋过渡'),('foldrear','坐姿后幅'),('foldside','坐姿侧视'),('foldback','站姿斜后'),('foldstand','站姿侧视')]
for j,(key,name) in enumerate(cases):
 sn='V53.11 · '+str(j+11)+' '+name+('   Y3 Y4 Y5' if j==0 else '   Y3 Y4' if j==1 else '   Y3 Y5')
 s=bpy.data.scenes.get(sn)
 if not s:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath='D:/model/V53.11/FoldStudy/Mapping/'+key+'.glb')
 assert len([o for o in s.objects if o.name.startswith('V5311_')])==(3 if j==0 else 2)
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  r=space.region_3d
  r.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO'
  r.view_location=(0,0,.84)
  r.view_distance=max(1.48,1.30*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  r.update()
  area.tag_redraw()
print('loaded',c.window.scene.name,len(bpy.data.scenes))
