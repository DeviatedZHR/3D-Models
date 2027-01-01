"""V55.4-M1. Current L1, with a separate NLA performance after its archival shots."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
def tool(key):return (base/'Tools'/(key+'.py')).read_text('utf8')
exec(tool('move'))
exec(tool('eyes'))
exec(tool('follow'))
exec(tool('textile'))
animate554();express()
report=follow554(s,ks,first,last,fits=False)
(base/'Audit'/('follow-'+tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
for key,frame in [('问好 · 起',180),('掌心向外',208),('收手',248),('欠身致意',296),('回看',339)]:
 s.timeline_markers.new(key,frame=frame)
s['V554_来源']='L1 / '+hashlib.sha256(path.read_bytes()).hexdigest()
s['V554_动作']='180–354 帧，空格试播。0–171 帧保留 L1。右臂提取自双手挥手，躯干与颈部采用普通鞠躬，双脚固定。'
s['V554_表情']='M1 动作有独立的表情轨。旧 L1 试播文本仅适用于未占用的表情轨道。'
s['V554_授权']='© 2022 Bandai Namco Research Inc. / CC BY-NC 4.0. 详见文本 M1 · 动捕来源。'
tt=bpy.data.texts.new('M1 · 动捕来源');tt.write((base/'MOTION.md').read_text('utf8'));tt.use_fake_user=True
cam0=s.camera
newcam=cam0.copy();newcam.data=cam0.data.copy();s.collection.objects.link(newcam)
newcam.name='554 · 全身问候';newcam.animation_data_clear();newcam.data.animation_data_clear()
for co in newcam.constraints:co.mute=True
s.camera=newcam
newcam.data.type='ORTHO';newcam.data.ortho_scale=1.88
newcam.data.shift_x=newcam.data.shift_y=0.;newcam.data.sensor_fit='AUTO'
R=Euler((radians(86),0.,radians(-7)),'XYZ').to_matrix();M=R.to_4x4()
M.translation=Vector((-.019,-.025,.85))+R@Vector((0,0,2.8));newcam.matrix_world=M
s.render.resolution_percentage=100;s.render.resolution_x=1120;s.render.resolution_y=1600
s.render.filepath='//../Temp/M1_';s.render.use_compositing=True
s.frame_end=last;s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=last
s.frame_set(208);update()
for window in bpy.context.screen.areas:
 if window.type=='VIEW_3D':
  sp=window.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
  rv=sp.region_3d;rv.view_location=(-.011,-.01,.85);rv.view_distance=2.43;rv.view_perspective='ORTHO';rv.view_rotation=newcam.matrix_world.to_quaternion()
if mode=='create':
 out=base/'Blender'/('基石少女-V55.4-'+tag+'.blend')
 assert not out.exists()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
 print('saved',out,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
