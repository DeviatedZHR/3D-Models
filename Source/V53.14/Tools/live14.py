import bpy,mathutils,math
from pathlib import Path
base=Path('D:/model/V53.14') if '__file__' not in globals() else Path(__file__).resolve().parents[1]
if not (base/'Mapping/front14.glb').is_file():base=Path('D:/model/V53.14')
c=bpy.context
cases=[('front14','站姿正面'),('stand14','站姿侧面'),('back14','屈髋斜后'),('squat14','半蹲'),('contact14','落座'),('gray14','坐姿灰模'),('rise14','起身'),('rear14','坐稳后幅'),('leaving14','起身后幅'),('sitting14','坐稳侧面'),('upper14','内搭举臂'),('cross14','内搭交臂'),('oblique14','内搭斜侧'),('inner14','内搭正侧')]
for j,(key,name) in enumerate(cases):
 sn='V53.14 · '+str(j+1)+'  '+name+'   A1  |  B1'
 s=bpy.data.scenes.get(sn)
 if s is None:
  s=bpy.data.scenes.new(sn)
  c.window.scene=s
  bpy.ops.import_scene.gltf(filepath=str(base/'Mapping'/(key+'.glb')))
  s['preview']='V53.14 static pair'
 assert len([o for o in s.objects if o.name.startswith('V5314_')])==2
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
