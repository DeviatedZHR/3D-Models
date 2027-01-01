import bpy,mathutils,math
c=bpy.context
cases=[('front16','站姿正面'),('stand16','站姿侧面'),('back16','屈髋斜后'),('squat16','半蹲'),('contact16','落座'),('gray16','坐姿灰模'),('rise16','起身'),('rear16','坐稳后幅'),('leaving16','起身后幅'),('sitting16','坐稳侧面'),('upper16','内搭举臂'),('cross16','内搭交臂'),('oblique16','内搭斜侧'),('inner16','内搭正侧'),('hug16','外衣交臂'),('lift16','外衣举臂'),('yoke16','内搭正面'),('yokeback16','内搭背面'),('waistback16','外衣背腰')]
for j,(key,name) in enumerate(cases):
 sn='V53.16 · '+str(j+1)+'  '+name+'   C1  |  D1'
 s=bpy.data.scenes.get(sn)
 if s is None:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath='D:/model/V53.16/Mapping/'+key+'.glb')
  s['preview']='V53.16 static pair'
 assert len([o for o in s.objects if o.name.startswith('V5315_')])==2
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  r=space.region_3d
  r.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  r.view_perspective='ORTHO'
  r.view_location=(0,0,1.205)
  r.view_distance=max(.9,.38*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  r.update()
  area.tag_redraw()
print('loaded',c.window.scene.name,len(bpy.data.scenes))
