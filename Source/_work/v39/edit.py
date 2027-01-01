import bpy,sys
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;r=s.render;r.resolution_x=1600;r.resolution_y=1040;r.resolution_percentage=100;r.fps=24;r.fps_base=1.0
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.frame_start=1;s.frame_end=int(sys.argv[-1]);seq=s.sequence_editor_create();r.use_sequencer=True
frames=[x-700 for x in [701,734,776,818,852,918,954,981,1004,1028,1066,1115,1161]]
for i,f in enumerate(frames[:-1]):
 a=seq.strips.new_image(str(i),str(v/'cards'/(str(i)+'.png')),channel=1,frame_start=f,fit_method='ORIGINAL')
 a.frame_final_duration=frames[i+1]-f
def strip_of(c,a,b,ch,x):
 first=c/('f%04d.png'%a)
 strip=seq.strips.new_image(first.name, str(first),channel=ch,frame_start=a-700,fit_method='ORIGINAL')
 for f in range(a+1,b+1):
  item='f%04d.png'%f;assert (c/item).is_file(),item;strip.elements.append(item)
 strip.blend_type='ALPHA_OVER';strip.transform.offset_x=x;strip.transform.offset_y=-17
 assert strip.frame_final_duration==b-a+1
strip_of(v.parent/'v38/views/motion',701,980,2,-400)
strip_of(v/'views/motionfixed',981,1160,2,-400)
strip_of(v/'views/motionfinal',701,1160,3,400)
s.frame_set(1)
r.use_file_extension=True
if s.frame_end<5:
 r.image_settings.file_format='PNG';r.filepath=str(v/'slate.png');bpy.ops.render.render(write_still=True)
else:
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(v/('motion.mp4' if s.frame_end==460 else 'preview.mp4'))
 bpy.ops.render.render(animation=True)
