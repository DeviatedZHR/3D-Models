from pathlib import Path
D=Path(__file__).resolve().parents[1]
probe_path=D/'Temp/fold/基石少女-V57-S1.blend'
exec((D/'Tools/base.py').read_text('utf8'))
meta=json.loads((path.parent/'build-S1.json').read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
s.frame_set(354); update()
ns={'__name__':'edgeguard','__file__':str(base/'Tools/edgeguard.py')}
exec(tool('edgeguard'),ns)
meta['edgeguard']=ns['install_edgeguard'](s)
s.frame_set(2460);update()
assert s.camera.name.startswith('S1')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
  rv=v.region_3d;rv.view_location=(0,.1,.83);rv.view_distance=3.15;rv.view_perspective='CAMERA';rv.view_camera_zoom=5.;rv.view_camera_offset=(0.,0.)
out=base/'Temp/ready'/path.name
out.parent.mkdir(exist_ok=True)
assert not out.exists()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Temp/ready/build-S1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
