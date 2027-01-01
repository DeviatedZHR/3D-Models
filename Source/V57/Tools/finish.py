cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam);cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='S1 · 转向、落座与招呼';s.camera=cam;cam.parent=None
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
cam.animation_data.action.name='S1 · 环绕机位';cam.data.animation_data.action.name='S1 · 变焦'
s.render.resolution_x=810;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/S1_'
s['V57_基础']='V56.1-R1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=order[2]["end"]
s['V57_说明']='2460–2851 转向、落座起身、转身招呼。关闭预览范围可看其余六段。衣片随姿势避让，惯性与步态在导入时计算。旧动作保留原有相机。'
for f,c in [(870,'Q1 · 动态实测'),(1900,'R1 · 转身与问候'),(2460,cam.name)]:
 marker=s.timeline_markers.new('机位 / '+c,frame=f);marker.camera=bpy.data.objects[c]
s.frame_set(first)
t=bpy.data.texts.new('S1 · 动捕与许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
