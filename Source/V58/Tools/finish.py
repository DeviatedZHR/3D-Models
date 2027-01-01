"""Create an independent camera and preview range for the production scene."""
cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam)
cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='T1 · 快转、蹲起与举臂';s.camera=cam;cam.parent=None
cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0;cam.data.sensor_fit='AUTO'
for con in cam.constraints:con.mute=True
exec(tool('camera'))
for i in range(first,order[-1]['end']+1):
 ang,scale,mid,el=frame(i)
 R=Euler((radians(90-el),0.,radians(ang)),'XYZ').to_matrix()
 cam.location=Vector(mid)+R@Vector((0,0,2.8))
 cam.rotation_mode='XYZ';cam.rotation_euler=Euler((radians(90-el),0.,radians(ang)),'XYZ')
 cam.data.ortho_scale=scale
 for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=i)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=i)
cam.animation_data.action.name='T1 · 环绕机位';cam.data.animation_data.action.name='T1 · 变焦'
s.render.resolution_x=810;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/T1_'
s['V58_基础']='V57-S1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=order[2]['end']
s['V58_说明']='3750–4014 急转、下蹲再起身、双臂过头。关闭预览范围可看更多测试。惯性在导入时计算。'
mark=s.timeline_markers.new('机位 / '+cam.name,frame=first);mark.camera=cam
s.frame_set(first)
t=bpy.data.texts.new('T1 · 动捕与许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
