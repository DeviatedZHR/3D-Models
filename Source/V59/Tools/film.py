"""Assemble direct native Cycles frame sequences in Blender. Optional separate or paired release."""
import bpy,sys,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
d=base/'Temp/frames'
a=base/'Audit'
meta=json.loads((a/'build-U1.json').read_bytes())
checks=json.loads((a/'scan-U1.json').read_bytes())
assert meta['sha256']==hashlib.sha256((base/'Blender/基石少女-V59-U1.blend').read_bytes()).hexdigest()
names={'face':'面部近景','full':'全身','pair':'双机位'}
which=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
test='test' in which
if test:which.remove('test')
count=28 if test else 528
def encode(k):
 if s.sequence_editor:s.sequence_editor_clear()
 e=s.sequence_editor_create();r=s.render
 pair=k=='pair'
 r.resolution_x=1440 if pair else 720;r.resolution_y=960;r.resolution_percentage=100
 r.fps=24;r.fps_base=1.;r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
 s.frame_start=1;s.frame_end=count
 manifest={}
 proof=json.loads((a/'passes.json').read_bytes()) if (a/'passes.json').exists() else None
 for j,v in enumerate(('full','face') if pair else [k]):
  files=[d/(v+str(i)+'.png')for i in range(4350,4350+count)]
  assert all(f.is_file() and f.stat().st_size>45000 for f in files)
  manifest[v]=[dict(f=i+4350,file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),camera=checks[str(i+4350)]['cams'][v]) for i,f in enumerate(files)]
  if proof:
   assert proof['final']==meta['sha256']
   for row in manifest[v]:
    row['render_source']=proof['final'] if v=='face' and row['f'] in proof['second_pass_face'] else proof['initial']
  assert len(set(x['sha256']for x in manifest[v]))==count
  t=e.strips.new_image(name=v,filepath=str(files[0]),channel=j+1,frame_start=1,fit_method='ORIGINAL')
  for f in files[1:]:t.elements.append(f.name)
  t.frame_final_duration=count
  assert t.frame_final_end==count+1
  if pair:
   t.transform.offset_x=-360 if j==0 else 360
   t.blend_type='ALPHA_OVER'
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 out=base/('Review/基石少女-V59-相逢-'+names[k]+'.mp4')
 if test:out=base/('Temp/test-'+k+'.mp4')
 r.filepath=str(out);r.use_file_extension=True
 bpy.ops.render.render(animation=True,scene=s.name)
 assert out.exists() and out.stat().st_size>7000
 if test:return
 (a/('film-'+k+'.json')).write_text(json.dumps(dict(source=meta['sha256'],file=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),shots=manifest),ensure_ascii=False,indent=1),'utf8')
 print('Encoded',out.name,out.stat().st_size,flush=True)
for k in which:encode(k)
