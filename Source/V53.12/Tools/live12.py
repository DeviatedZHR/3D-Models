import bpy,mathutils,math
c=bpy.context
cases=[('front12','站姿正面'),('stand12','站姿侧面'),('back12','屈髋斜后'),('squat12','半蹲'),('contact12','落座'),('gray12','坐姿灰模'),('rise12','起身'),('sitting12','坐稳侧面')]
for j,(key,name) in enumerate(cases):
 sn='V53.12 · '+str(j+1)+'  '+name+'   Y5  |  Z1'
 s=bpy.data.scenes.get(sn)
 if s is None:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath='D:/model/V53.12/Mapping/'+key+'.glb')
  s['preview']='V53.12 static pair'
 assert len([o for o in s.objects if o.name.startswith('V5312_')])==2
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  r=space.region_3d
  r.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO'
  r.view_location=(0,0,.76)
  r.view_distance=max(1.4,1.12*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  r.update()
  area.tag_redraw()
print('loaded',c.window.scene.name,len(bpy.data.scenes))
