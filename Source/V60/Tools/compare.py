"""V59 vs V60, 1:1 pixel pairing. Clock never restarts, cuts occur on both sides together."""
import bpy,sys,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
a=base/'Audit'
old=base.parent/'V59'
test='test' in sys.argv
meta=json.loads((a/'build-V2.json').read_bytes())
source=json.loads((old/'Audit/build-U1.json').read_bytes())
old_frames=json.loads((old/'Audit/frame-index.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base/'Blender/基石少女-V60-V2.blend')==meta['sha256']
assert sha(old/'Blender/基石少女-V59-U1.blend')==source['sha256']==meta['source']
s=bpy.context.scene
e=s.sequence_editor_create();r=s.render
r.resolution_x=1440;r.resolution_y=960;r.resolution_percentage=100
r.fps=24;r.fps_base=1.;r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
count=8 if test else 528
s.frame_start=1;s.frame_end=count
cuts=[(0,'full')] if test else [(0,'face'),(76,'full'),(110,'insert'),(198,'full'),(242,'face'),(306,'insert'),(371,'full'),(425,'face')]
rows=[];filesets=[]
for (begin,view),end in zip(cuts,[c[0] for c in cuts[1:]]+[count]):
 seq=[]
 for j,id in enumerate(('U1','V2')):
  d=base/'Temp'/('detail'+id) if view=='insert' else base/'Temp/final' if j else old/'Temp/frames'
  files=[d/(view+str(f+4350)+'.png')for f in range(begin,end)]
  js=[]
  for f in files:
   assert f.is_file()
   z=old_frames[f.stem] if not j and view!='insert' else json.loads(f.with_suffix('.json').read_bytes())
   assert z['sha']==sha(f)
   if j or view=='insert':assert z['samples']==5 and z['quality']==80
   if j or view=='insert':assert z['source']==(meta['sha256'] if j else source['sha256'])
   js.append(z)
  seq.append(js)
  t=e.strips.new_image(name=id+' / '+str(begin+1),filepath=str(files[0]),channel=j+1,frame_start=begin+1,fit_method='ORIGINAL')
  for f in files[1:]:t.elements.append(f.name)
  t.frame_final_duration=len(files);t.transform.offset_x=-360 if j==0 else 360;t.blend_type='ALPHA_OVER'
  assert t.frame_final_end==end+1 and t.frame_final_start==begin+1
 for i,(u,v) in enumerate(zip(*seq),begin):
  assert u['frame']==v['frame']==i+4350
  if view=='insert':assert u['camera']==v['camera']
  rows.append([i+4350,view,u['sha'],v['sha']])
for j,label in enumerate(('V59','V60')):
 t=e.strips.new_effect(name=label,type='TEXT',channel=4+j,frame_start=1,length=count)
 t.text=label;t.font_size=28;t.use_bold=True;t.location=((66+720*j)/1440,918/960)
 t.anchor_x='CENTER';t.anchor_y='CENTER';t.alignment_x='CENTER'
 t.color=(.92,.95,1.,1.) if not j else (.85,.965,1.,1.)
 t.use_box=True;t.box_margin=.009;t.box_color=(.028,.045,.108,.72);t.box_roundness=.36;t.blend_type='ALPHA_OVER'
assert len(rows)==count
if test:
 r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG'
 r.filepath=str(base/'Temp/comparison-test.png');bpy.ops.render.render(write_still=True)
else:
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 out=base/'Review/基石少女-V59-V60-同步对照.mp4'
 r.filepath=str(out);r.use_file_extension=True
 bpy.ops.render.render(animation=True,scene=s.name)
 assert out.exists() and out.stat().st_size>7000
 (a/'film-compare.json').write_text(json.dumps(dict(file=out.name,source=meta['sha256'],previous=source['sha256'],sha256=sha(out),rows=rows,cuts=cuts),ensure_ascii=False,indent=1),'utf8')
