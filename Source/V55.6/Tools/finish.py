cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam);cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='P1 · 全身与问候';s.camera=cam;cam.parent=None
cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0;cam.data.sensor_fit='AUTO'
for con in cam.constraints:con.mute=True
exec(tool('dolly'))
for i in range(nt):
 ang,scale,mid,el=frame(i)
 R=Euler((radians(90-el),0.,radians(ang)),'XYZ').to_matrix()
 cam.location=Vector(mid)+R@Vector((0,0,2.8))
 cam.rotation_mode='XYZ';cam.rotation_euler=R.to_euler()
 cam.data.ortho_scale=scale
 for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=first+i)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=first+i)
cam.animation_data.action.name='P1 · 环绕机位';cam.data.animation_data.action.name='P1 · 变焦'
s.render.resolution_x=900;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/P1_'
s['V556_基础']='V55.5-N1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s['V556_预览']='540–863 帧，转身、坐下、起身、挥手。原有动作留在 0–531 帧。'
s['V556_署名']='HOLD / RAI Institute & Boston Dynamics, CC BY 4.0. CMU Graphics Lab, NSF EIA-0196217. © 2022 Bandai Namco Research Inc., CC BY-NC 4.0.'
s['V556_说明']='袖根和内搭按姿态与间距动态调整。第 540 帧起启用分层屈髋修形。坐垫高度按本段动捕标定，未启用通用物理解算。'
t=bpy.data.texts.new('P1 · 动捕与许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for f,name in [(540,'转身'),(620,'双脚站稳'),(636,'落座'),(687,'坐稳'),(732,'起身'),(771,'站定'),(781,'抬手'),(797,'问候'),(839,'收手')]:s.timeline_markers.new(name,frame=f)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
