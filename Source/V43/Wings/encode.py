"""Run in a blank Blender process. No scene saves or character edits."""
from pathlib import Path
import bpy
work=Path(__file__).resolve().parent
frames=sorted((work/'Scratch/wing43orbit').glob('frame*.jpg'))
assert len(frames)==288 and all(f.name=='frame%04d.jpg'%i for i,f in enumerate(frames))
scene=bpy.context.scene
r=scene.render
r.fps=24
r.fps_base=1
scene.frame_start=1
scene.frame_end=288
r.resolution_percentage=100
r.resolution_x=1920
r.resolution_y=1160
r.use_sequencer=True
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.sequencer_colorspace_settings.name='sRGB'
track=scene.sequence_editor_create()
item=track.strips.new_image('F719 · Edge WebGL 2',str(frames[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
for path in frames[1:]:item.elements.append(path.name)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.ffmpeg_preset='GOOD'
r.ffmpeg.audio_codec='NONE'
r.filepath=str(work/'基石少女-V43-光羽与银发环拍.mp4')
scene.frame_set(1)
bpy.ops.render.render(animation=True)
file=Path(r.filepath)
assert file.is_file() and file.stat().st_size>32768
video=track.strips.new_movie('Readback',str(file),channel=2,frame_start=1)
assert video.frame_duration==288 and abs(video.fps-24)<.001
print('READBACK_OK',video.frame_duration,video.fps,file.stat().st_size)
