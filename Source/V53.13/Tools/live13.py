import bpy,mathutils,math
c=bpy.context
cases=[('front13','站姿正面'),('stand13','站姿侧面'),('back13','屈髋斜后'),('squat13','半蹲'),('contact13','落座'),('gray13','坐姿灰模'),('rise13','起身'),('inner13','内搭侧面'),('upper13','举臂侧面'),('rear13','坐稳后幅'),('leaving13','起身后幅'),('sitting13','坐稳侧面')]
for j,(key,name) in enumerate(cases):
 sn='V53.13 · '+str(j+1)+'  '+name+'   Z1  |  A1'
 s=bpy.data.scenes.get(sn)
 if s is None:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath='D:/model/V53.13/Mapping/'+key+'.glb')
  s['preview']='V53.13 static pair'
 assert len([o for o in s.objects if o.name.startswith('V5313_')])==2
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  r=space.region_3d
  r.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO'
  r.view_location=(0,0,.73)
  r.view_distance=max(1.54,1.21*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  r.update()
  area.tag_redraw()
print('loaded',c.window.scene.name,len(bpy.data.scenes))
