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

r.resolution_x=2528;r.resolution_y=1128
sub=int(mode) if mode.isdigit()else 576;s.frame_end=sub
loc=[701,719,785,813,884,900,959,965,1022,1029,1076,1092,1247,1277]
for i,(u,w) in enumerate(zip(loc,loc[1:])):
 add([p/'cards'/f't{i}.png'],1,begin=u-700,n=w-u)
cols=[[d/f'f{i:04d}.png' for i in range(701,1277)]for d in (p/'views/Master',p/'views/Game',p/'Look/film')]
for z,col in enumerate(cols):add(col[:sub],2+z,x=-832+832*z,y=0)
add([p/'cards'/f'f{i}.png'for i in range(701,701+sub)],5,x=-912,y=-520)
s.frame_set(1)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(p.parent/'基石少女-V41-原速动作对照.mp4' if sub==576 else p/'preview.mp4');bpy.ops.render.render(animation=True)
