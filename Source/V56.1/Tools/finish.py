cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam);cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='R1 · 转身与问候';s.camera=cam;cam.parent=None
cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0;cam.data.sensor_fit='AUTO'
for con in cam.constraints:con.mute=True
exec(tool('dolly'))
for i in range(nt):
 ang,scale,mid,el=frame(i)
 R=Euler((radians(90-el),0.,radians(ang)),'XYZ').to_matrix()
 cam.location=Vector(mid)+R@Vector((0,0,2.8))
 cam.rotation_mode='XYZ';cam.rotation_euler=Euler((radians(90-el),0.,radians(ang)),'XYZ')
 cam.data.ortho_scale=scale
 for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=first+i)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=first+i)
cam.animation_data.action.name='R1 · 环绕机位';cam.data.animation_data.action.name='R1 · 变焦'
s.render.resolution_x=900;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/R1_'
s['V56.1_基础']='V56-Q1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s.use_preview_range=True;s.frame_preview_start=1900;s.frame_preview_end=2159
s['V56.1_说明']='1900–2159 转身与问候，关闭预览范围可看 2160–2447 三段独立动作。腰羽与衣摆惯性需随新动作重算。袖口、接缝和跨步余量跟随姿态。'
t=bpy.data.texts.new('R1 · 动捕与许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
