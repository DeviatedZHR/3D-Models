from pathlib import Path
import bpy,mathutils,math
c=bpy.context
old=c.window.scene
for num,tag,name in [(1,'try','站姿'),(2,'gray','灰模'),(3,'inner','内搭侧视'),(4,'side','外衣斜前'),(5,'up','举臂接缝'),(6,'bend','屈膝'),(7,'seat','坐姿'),(8,'cross','交臂'),(9,'step','迈步'),(10,'sit','坐姿侧视')]:
 key=tag+'5311'
 dual=tag in ('seat','bend','up','sit')
 sn='V53.11 · '+str(num).zfill(2)+' '+name+('   Y0 与 Y3' if dual else '   Y0 至 Y3')
 s=bpy.data.scenes.get(sn)
 if not s:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[1]/'Mapping'/(key+'.glb')))
 assert len([o for o in s.objects if o.name.startswith('V5311_')])==(2 if dual else 4)
 print(sn,len(s.objects))
c.window.scene=s
for area in c.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  reg=space.region_3d
  reg.view_rotation=mathutils.Euler((math.pi/2,0,0)).to_quaternion()
  reg.view_perspective='ORTHO'
  reg.view_location=(0,0,.70)
  reg.view_distance=max(1.5,1.1*area.width/area.height)
  space.overlay.show_overlays=False
  space.shading.type='SOLID'
  space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True
  reg.update()
  area.tag_redraw()
