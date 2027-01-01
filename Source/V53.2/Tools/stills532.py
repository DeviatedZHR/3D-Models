from pathlib import Path
import bpy,hashlib,sys,json
R=Path(__file__).resolve().parents[1];p=Path.home()/'Downloads/下载 (6).mp4'
if '--' in sys.argv:p=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.frame_start=1;s.frame_end=460
r=s.render;r.resolution_x=2160;r.resolution_y=2880;r.resolution_percentage=100;r.fps=60;r.fps_base=1
r.use_sequencer=True;r.use_compositing=False;r.use_file_extension=False
s.view_settings.view_transform='Standard';s.view_settings.look='None'
strip=s.sequence_editor_create().strips.new_movie('video6',str(p),1,1)
print(strip.fps,strip.frame_duration)
assert abs(strip.fps-60)<.1
r.image_settings.file_format='WEBP';r.image_settings.quality=91;r.image_settings.color_mode='RGB'
r.resolution_percentage=50
out=dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),fps=strip.fps,samples=[])
for t in [1.23,4.85,6.30]:
 i=round(t*60)
 s.frame_set(1+i)
 dest=R/'Review/Studio'/f'video6-{i}.webp'
 r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 out['samples'].append(dict(frame_from_zero=i,seconds=round(i/60,5),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
(R/'Audit/video6.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
