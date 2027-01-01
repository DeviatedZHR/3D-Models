import bpy
from pathlib import Path
p=Path(__file__).resolve().parent.parent
s=bpy.context.scene;r=s.render;r.fps=24;r.fps_base=1;r.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
t=s.sequence_editor_create();r.use_sequencer=True
import sys
name=sys.argv[-1]
files=sorted((p/'Work/Scratch'/(name+'43')).glob('frame*.jpg'));n=360 if name=='Take' else 576
assert len(files)==n
item=t.strips.new_image('Edge • Three.js',str(files[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
for f in files[1:]:item.elements.append(f.name)
s.frame_start=1;s.frame_end=n;r.resolution_x=1280 if name=="Take" else 1440;r.resolution_y=960
s.frame_set(1)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(p/('基石少女-V43-'+('角色互动实录' if name=='Take' else '全片同帧回归')+'.mp4'));bpy.ops.render.render(animation=True)
