"""Save the two continuous camera tracks and parent the skin light masks to the rig."""
exec(tool('projection'))
assert 'remap' not in args
map_masks()
exec(tool('camera'))
# The tracked head anchor comes from an evaluated build with the identical pose tracks.
srcscan=base/'Audit/scan-D2.json'
scan=json.loads(srcscan.read_bytes())
paths=prepare(meta,scan)
meta['camera_anchor']=str(srcscan.name)
meta['camera_anchor_sha']=hashlib.sha256(srcscan.read_bytes()).hexdigest()
meta['mapped']={n.name:n.object.name for n in obj('0010').data.materials[0].node_tree.nodes if n.type=='TEX_COORD' and n.object}
assert len(meta['mapped'])==6
meta['cameras']={}
for view,label in [('face','近景'),('full','全身')]:
 name='U1 · 相逢 / '+label
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(cam);cam.data.display_size=.17
 location=[];rotation=[];lenses=[]
 for i in range(len(meta['notes'])):
  place(cam,i,view)
  location.append(tuple(cam.location));rotation.append(tuple(cam.rotation_quaternion));lenses.append([cam.data.lens])
 strip_action(cam,name+' · 机身',dict(location=location,rotation_quaternion=rotation))
 strip_action(cam.data,name+' · 镜头',dict(lens=lenses))
 meta['cameras'][view]=cam.name
s.camera=cam
s.render.resolution_x=720;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
s.render.filepath='//../Temp/U1_'
s['V59_来源']='V58-T1 / '+meta['source']
s['V59_说明']='4350–4877，24 fps，连续表演。切换拍摄机位请在时间轴第4350帧选中所需相机并绑定，或在场景属性中选择。摄影棚仅在出片时应用。'
s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=order[-1]['end']
mark=s.timeline_markers.new('相机 / 相逢',frame=first);mark.camera=cam
for k,n in [('notice','看向你'),('walk','走近'),('wave','挥手'),('bow','致意'),('side','侧望')]:
 s.timeline_markers.new('U1 · '+n,frame=first+q['events'][k])
t=bpy.data.texts.new('U1 · 表演说明与动捕许可');t.write((base/'MOTION.md').read_text('utf8'));t.use_fake_user=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  v.camera=cam
  rv=v.region_3d;rv.view_location=(.6,1,.87);rv.view_distance=4.2;rv.view_perspective='CAMERA';rv.view_camera_zoom=3.;rv.view_camera_offset=(0.,0.)
s.frame_set(first);update()
