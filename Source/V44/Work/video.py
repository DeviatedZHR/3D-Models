import bpy
from pathlib import Path
p=Path(__file__).resolve().parent.parent
s=bpy.context.scene;r=s.render;r.fps=24;r.fps_base=1;r.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
t=s.sequence_editor_create();r.use_sequencer=True
import sys
name=sys.argv[-1]
files=sorted((p/'Work/Scratch'/(name+'44')).glob('frame*.jpg'));n=dict(Take=360,Compare=673,Slow=159,Orbit=288)[name]
assert len(files)==n
item=t.strips.new_image('Edge • Three.js',str(files[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
for f in files[1:]:item.elements.append(f.name)
s.frame_start=1;s.frame_end=n;r.resolution_x=1280 if name=="Take" else 1440;r.resolution_y=960
if name=="Orbit":r.resolution_x=1920;r.resolution_y=1160
s.frame_set(1)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(p/('基石少女-V44-'+dict(Take='网页互动实录',Compare='全片修正开关对照',Slow='接触慢放',Orbit='银发与光羽环拍')[name]+'.mp4'))
bpy.ops.render.render(animation=True)
