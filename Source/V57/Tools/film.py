"""Assemble the original Cycles frames in Blender VSE. No soundtrack."""
from pathlib import Path
import bpy,sys
base=Path(__file__).resolve().parents[1]
d=base/'Temp/film'
history='history' in sys.argv
prefix,n,title=('H',144,'历史动作复测')if history else ('S1',392,'转向落座与招呼')
sc=bpy.context.scene;e=sc.sequence_editor_create();r=sc.render
r.resolution_x=810;r.resolution_y=1080;r.resolution_percentage=100
r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequencer_colorspace_settings.name='sRGB';r.fps=24
for idx in range(n):
 path=d/(prefix+'-%03d.png'%idx)
 if history and (base/'Temp/wide'/path.name).is_file():path=base/'Temp/wide'/path.name
 assert path.is_file()
 t=e.strips.new_image(name='S1 '+str(idx),filepath=str(path),channel=1,frame_start=idx+1,fit_method='ORIGINAL');t.frame_final_duration=1
sc.frame_start=1;sc.frame_end=n
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(base/('Review/基石少女-V57-'+title+'.mp4'));r.use_file_extension=True
bpy.ops.render.render(animation=True)
