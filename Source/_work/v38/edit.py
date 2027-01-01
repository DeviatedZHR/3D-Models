import bpy,sys
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;r=s.render;r.resolution_x=1058;r.resolution_y=900;r.resolution_percentage=100;r.fps=24;r.fps_base=1.0
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.frame_start=1;s.frame_end=int(sys.argv[-1]);seq=s.sequence_editor_create();r.use_sequencer=True
frames=[1,34,52,76,118,152,176,218,254,281]
for i,f in enumerate(frames[:-1]):
 a=seq.strips.new_image(str(i),str(v/'cards'/(str(i)+'.png')),channel=1,frame_start=f,fit_method='ORIGINAL')
 a.frame_final_duration=frames[i+1]-f
c=v/'views/motion'
strip=seq.strips.new_image('V38',str(c/'f0701.png'),channel=2,frame_start=1,fit_method='ORIGINAL')
for f in range(2,s.frame_end+1):
 item=f'f{f+700:04d}.png';assert (c/item).is_file(),item;strip.elements.append(item)
strip.blend_type='ALPHA_OVER';strip.transform.offset_x=144;strip.transform.offset_y=0
s.frame_set(1)
print('strip',strip.frame_final_duration,strip.transform.scale_x,strip.transform.scale_y)
r.use_file_extension=True
if s.frame_end<5:
 r.image_settings.file_format='PNG';r.filepath=str(v/'slate.png');bpy.ops.render.render(write_still=True)
else:
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(v/('motion.mp4' if s.frame_end==280 else 'preview.mp4'))
 bpy.ops.render.render(animation=True)
