from pathlib import Path
import json,bpy,sys
p=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;r=s.render;r.fps=24;r.fps_base=1;r.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
t=s.sequence_editor_create();r.use_sequencer=True;mode=sys.argv[-1]
def add(files,z,x=0,y=0,begin=1,n=None):
 p0=Path(files[0]);assert p0.stat().st_size>0
 item=t.strips.new_image(f'{begin} · {z}',str(p0),channel=z,frame_start=begin,fit_method='ORIGINAL')
 for f in files[1:]:
  f=Path(f);assert f.is_file()and f.stat().st_size>0 and f.parent==p0.parent,str(f);item.elements.append(f.name)
 item.blend_type='ALPHA_OVER';item.transform.offset_x=x;item.transform.offset_y=y
 if n:item.frame_final_duration=n
 assert item.frame_final_duration==(n or len(files))
s.frame_start=1
if mode=='layers':
 r.resolution_x=1040;r.resolution_y=432;s.frame_end=72
 add([p/'sectionview'/f'{i:02d}.png'for i in range(72)],1)
else:
 r.resolution_x=1010;r.resolution_y=860
 sub=int(mode) if mode.isdigit()else 576;s.frame_end=sub
 loc=[701,719,785,813,884,900,959,965,1022,1029,1076,1092,1247,1277]
 for i,(u,w) in enumerate(zip(loc,loc[1:])):
  add([p/'cards'/f't{i}.png'],1,begin=u-700,n=w-u)
 d=p.parent/'v395'
 if (p/'views/D/f0701.png').exists():base=[p/'views/D'/f'f{i:04d}.png' for i in range(701,1277)]
 else:base=[d/r[2] for r in json.loads((d/'cut.json').read_text())]
 up=[p/'views/Final'/f'f{i:04d}.png'for i in range(701,1277)]
 for z,col in enumerate([base,up]):
  u=0
  for i in range(1,sub+1):
   if i==sub or col[i].parent!=col[i-1].parent:
    add(col[u:i],2+z,x=-246+492*z,y=-5,begin=u+1);u=i
 add([p/'cards'/f'f{i}.png'for i in range(701,701+sub)],4,x=-160,y=-386)
 if sub==576:(p/'cut.json').write_text(json.dumps([[str(x.relative_to(p.parent)),str(y.relative_to(p.parent))] for x,y in zip(base,up)],indent=1),'utf8')
s.frame_set(1)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(p/(mode+'.mp4'));bpy.ops.render.render(animation=True)
