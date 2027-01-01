"""Assemble direct native Cycles frame sequences in Blender. Optional separate or paired release."""
import bpy,sys,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
d=base/'Temp/final'
a=base/'Audit'
meta=json.loads((a/'build-W1.json').read_bytes())
checks=meta['paths']
assert meta['sha256']==hashlib.sha256((base/'Blender/基石少女-V61-W1.blend').read_bytes()).hexdigest()
names={'face':'面部近景','full':'全身','pair':'双机位'}
which=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
test='test' in which
if test:which.remove('test')
count=28 if test else 336
def encode(k):
 more=k.startswith('DW')
 data=json.loads((a/('build-'+k+'.json')).read_bytes()) if more else meta
 if more:
  assert data['sha256']==hashlib.sha256((base/('Temp/基石少女-V61-'+k+'.blend')).read_bytes()).hexdigest()
 first=5400 if more else 4900
 n=252 if more else count
 if s.sequence_editor:s.sequence_editor_clear()
 e=s.sequence_editor_create();r=s.render
 pair=k=='pair'
 r.resolution_x=1440 if pair else 840 if more else 720;r.resolution_y=960;r.resolution_percentage=100
 r.fps=24;r.fps_base=1.;r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
 s.frame_start=1;s.frame_end=n
 manifest={}
 for j,v in enumerate(('full','face') if pair else ['full'] if more else [k]):
  files=[(base/'Temp'/k if more else d)/(v+str(i)+'.png')for i in range(first,first+n)]
  assert all(f.is_file() and f.stat().st_size>45000 for f in files)
  manifest[v]=[dict(f=i+first,file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),camera=data['paths'][v][i]) for i,f in enumerate(files)]
  for f,row in zip(files,manifest[v]):
   p=json.loads(f.with_suffix('.json').read_bytes())
   assert p['sha']==row['sha256'] and p['source']==data['sha256'] and p['frame']==row['f'] and p['quality']==80 and p['samples']>=6
  assert len(set(x['sha256']for x in manifest[v]))==n
  t=e.strips.new_image(name=v,filepath=str(files[0]),channel=j+1,frame_start=1,fit_method='ORIGINAL')
  for f in files[1:]:t.elements.append(f.name)
  t.frame_final_duration=n
  assert t.frame_final_end==n+1
  if pair:
   t.transform.offset_x=-360 if j==0 else 360
   t.blend_type='ALPHA_OVER'
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 out=base/('Review/基石少女-V61-急转蹲起与举臂.mp4' if more else 'Review/基石少女-V61-引路-'+names[k]+'.mp4')
 if test:out=base/('Temp/test-'+k+'.mp4')
 r.filepath=str(out);r.use_file_extension=True
 bpy.ops.render.render(animation=True,scene=s.name)
 assert out.exists() and out.stat().st_size>7000
 if test:return
 (a/('film-'+k+'.json')).write_text(json.dumps(dict(source=data['sha256'],file=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),shots=manifest),ensure_ascii=False,indent=1),'utf8')
 print('Encoded',out.name,out.stat().st_size,flush=True)
for k in which:encode(k)
