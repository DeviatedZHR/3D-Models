cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam);cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='Q1 · 动态实测';s.camera=cam;cam.parent=None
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
cam.animation_data.action.name='Q1 · 环绕机位';cam.data.animation_data.action.name='Q1 · 变焦'
s.render.resolution_x=900;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/Q1_'
s['V56_基础']='V55.6-P1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s.frame_preview_end=1426
labelsUSB={'probeWalkA':'侧步','probeWalkB':'急转向','probeArmsA':'普通鞠躬','probeArmsB':'双手挥动'}
for mark in s.timeline_markers:
 for old,new in labelsUSB.items():
  if mark.name.endswith(old):mark.name='Q1 / '+new
s['V56_预览']='870–1426 帧 · 24 fps · 变速行走、变向行走、转弯减速、左手挥手、鞠躬致意。取消预览范围可看 1427–1890 帧的侧步、急转、普通鞠躬和双手挥动。旧片段在 0–863 帧。'
s['V56_署名']='HOLD / RAI Institute & Boston Dynamics, CC BY 4.0. CMU Graphics Lab, NSF EIA-0196217. © 2022 Bandai Namco Research Inc., CC BY-NC 4.0.'
s['V56_说明']='肩线、躯干、腿部驱动松量。四区衣摆和腰羽惯性已按动捕烘焙。替换动作时请重新求解。各段独立拍摄，切点不是连续动作。'
t=bpy.data.texts.new('Q1 · 动捕与许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
