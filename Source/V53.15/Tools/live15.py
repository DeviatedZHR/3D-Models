import bpy,mathutils,math
c=bpy.context
cases=[('front15','站姿正面'),('stand15','站姿侧面'),('back15','屈髋斜后'),('squat15','半蹲'),('contact15','落座'),('gray15','坐姿灰模'),('rise15','起身'),('rear15','坐稳后幅'),('leaving15','起身后幅'),('sitting15','坐稳侧面'),('upper15','内搭举臂'),('cross15','内搭交臂'),('oblique15','内搭斜侧'),('inner15','内搭正侧'),('hug15','外衣交臂'),('lift15','外衣举臂')]
for j,(key,name) in enumerate(cases):
 sn='V53.15 · '+str(j+1)+'  '+name+'   B1  |  C1'
 s=bpy.data.scenes.get(sn)
 if s is None:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath='D:/model/V53.15/Mapping/'+key+'.glb')
  s['preview']='V53.15 static pair'
 assert len([o for o in s.objects if o.name.startswith('V5315_')])==2
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  r=space.region_3d
  r.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO'
  r.view_location=(0,0,1.17)
  r.view_distance=max(1.48,.88*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  r.update()
  area.tag_redraw()
print('loaded',c.window.scene.name,len(bpy.data.scenes))
