from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
def tool(n):return (base/'Tools'/(n+'.py')).read_text('utf8')
for n in ('actions','walk','follow','seam555'):exec(tool(n))
carrier=animate555()
rep=follow554(s,ks,first,last,fits=False)
exec(tool('hem'))
rep['hem']=hem555(s,first,last)
rep['seam']=seam555(s,first,last)
(base/'Audit'/('follow-'+tag+'.json')).write_text(json.dumps(rep,ensure_ascii=False,indent=2),'utf8')
cam=s.camera.copy();cam.data=s.camera.data.copy();s.collection.objects.link(cam);cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='555 · 跟拍';s.camera=cam;cam.parent=carrier
rot=Euler((radians(86),0.,radians(18)),'XYZ').to_matrix();M=rot.to_4x4()
M.translation=Vector((-.01,-.022,.843))+rot@Vector((0,0,3.4));cam.matrix_basis=M
cam.data.ortho_scale=1.93
cam.parent=None
exec(tool('dolly'))
for i in range(nt):
 ang,scale,mid,el=frame(i)
 R=Euler((radians(90-el),0.,radians(ang)),'XYZ').to_matrix()
 cam.location=Vector(mid)+R@Vector((0,0,2.8))
 cam.rotation_mode='XYZ';cam.rotation_euler=R.to_euler()
 cam.data.ortho_scale=scale
 for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=first+i)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=first+i)
cam.animation_data.action.name='N1 · 跟拍机位';cam.data.animation_data.action.name='N1 · 镜头景别'
s.render.resolution_x=900;s.render.resolution_y=1200
s.render.filepath='//../Temp/N1_'
s['V555_基础']='V55.4-M1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s['V555_预览']='360–531 帧，走近、收步、挥手。180–354 仍可看 M1。'
s['V555_署名']='HOLD / RAI Institute & Boston Dynamics, CC BY 4.0. © 2022 Bandai Namco Research Inc., CC BY-NC 4.0.'
if (base/'MOTION.md').exists():
 t=bpy.data.texts.new('N1 · 动捕来源');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for i,name in [(0,'迈步'),(37,'左脚落地'),(52,'换步'),(75,'停步'),(105,'问好'),(149,'收手'),(171,'站定')]:s.timeline_markers.new(name,frame=first+i)
s.frame_set(382);update()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,-.91,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
out=base/('Blender' if mode=='create' else 'Temp')/('基石少女-V55.5-'+tag+'.blend')
assert not out.exists() and ((mode=='test')==tag.startswith('T'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
print('saved',out,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
