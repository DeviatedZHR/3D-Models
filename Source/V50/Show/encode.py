"""Blender VSE with Standard sRGB, no filters, resized screens or interpolated frames."""
from pathlib import Path
import bpy,sys,json
p=Path(__file__).resolve().parent
for job in sys.argv[sys.argv.index('--')+1:]:
  name={'wave':'挥手接缝对照','plus':'七段动作八向检查'}[job]
  meta=json.loads((p/(job+'.json')).read_bytes())
  bpy.ops.wm.read_factory_settings(use_empty=True)
  s=bpy.context.scene;r=s.render;r.threads_mode='FIXED';r.threads=6;r.fps=24;r.fps_base=1;r.resolution_percentage=100
  s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
  t=s.sequence_editor_create();r.use_sequencer=True
  files=sorted((p/'Frames').glob('movie-'+job+'-*.jpg'))
  assert len(files)==meta['count']
  item=t.strips.new_image('Edge • Three.js',str(files[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
  for f in files[1:]:item.elements.append(f.name)
  s.frame_start=1;s.frame_end=len(files);r.resolution_x=meta['width'];r.resolution_y=meta['height'];s.frame_set(1)
  if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
  r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH';r.ffmpeg.ffmpeg_preset='REALTIME' if len(files)>180 else 'GOOD';r.ffmpeg.audio_codec='NONE'
  r.filepath=str(p/('基石少女-V50-'+name+'.mp4'))
  bpy.ops.render.render(animation=True)
