import bpy,sys
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;r=s.render;r.resolution_x=1500;r.resolution_y=860;r.resolution_percentage=100;r.fps=24;r.fps_base=1.0
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.frame_start=1;s.frame_end=int(sys.argv[-1]);seq=s.sequence_editor_create();r.use_sequencer=True

import json
def put(names,ch,x,begin):
 f=v/names[0];strip=seq.strips.new_image(str(f.parent.name)+f.name, str(f),channel=ch,frame_start=begin,fit_method='ORIGINAL')
 for n in names[1:]:
  item=v/n;assert item.is_file() and item.parent==f.parent,n;strip.elements.append(item.name)
 strip.blend_type='ALPHA_OVER';strip.transform.offset_x=x;strip.transform.offset_y=-5
 assert strip.frame_final_duration==len(names)

loc=[701,719,785,813,884,900,959,965,1022,1029,1076,1092,1247,1277]
for k,(u,w) in enumerate(zip(loc,loc[1:])):
 strip=seq.strips.new_image('Plate '+str(k),str(v/'cards'/f't{k}.png'),channel=1,frame_start=u-700,fit_method='ORIGINAL')
 strip.frame_final_duration=w-u
def src(tag,f):
 if tag=='D' and any(lo<=f<=hi for lo,hi in [(710,733),(767,801),(894,915),(930,1038),(1075,1276)]):tag='Fix'
 if tag=='C'and (884<=f<=891 or 1083<=f<=1091 or f>=1246):tag='Calign'
 return f'views/{tag}/f{f:04}.png'
(v/'cut.json').write_text(json.dumps([[src(tag,f)for tag in 'BCD']for f in range(701,1277)],indent=1))
bounds=[701,710,734,767,802,884,892,894,916,930,1039,1075,1083,1092,1246,1277]
for h,tag in enumerate('BCD'):
 for lo,hi in zip(bounds,bounds[1:]):
  if lo>700+s.frame_end:continue
  put([src(tag,f) for f in range(lo,min(hi,701+s.frame_end))],h+2,(h-1)*492,lo-700)
put([f'cards/f{f}.png'for f in range(701,701+s.frame_end)],5,-403,1)
for c in seq.strips:
 if c.channel==5:c.transform.offset_y=-381
s.frame_set(1)
r.use_file_extension=True
if s.frame_end<5:
 r.image_settings.file_format='PNG';r.filepath=str(v/'slate.png');bpy.ops.render.render(write_still=True)
else:
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(v/('BCD.mp4' if s.frame_end==576 else 'preview.mp4'))
 bpy.ops.render.render(animation=True)
