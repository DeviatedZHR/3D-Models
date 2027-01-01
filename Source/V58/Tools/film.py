"""Assemble the individually verified full-frame Cycles renders in Blender VSE."""
import bpy,json,hashlib
from pathlib import Path
base=Path(__file__).resolve().parents[1]
d=base/'Temp/film'
sign=json.loads((base/'Audit/film-geometry.json').read_bytes())
h=hashlib.sha256((base/'Blender/基石少女-V58-T1.blend').read_bytes()).hexdigest()
assert sign['source']==h
sc=bpy.context.scene;e=sc.sequence_editor_create();r=sc.render
r.resolution_x=756;r.resolution_y=1008;r.resolution_percentage=100
r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequencer_colorspace_settings.name='sRGB';r.fps=24
frames=list(range(3750,4015))+list(range(4279,4322))
summary=[]
for idx,f in enumerate(frames):
 path=d/(str(f)+'.png')
 row=json.loads((d/(str(f)+'.json')).read_bytes())
 assert path.is_file() and row['geometry']==sign['frames'][str(f)] and row['size']==84 and row['frame']==f,f
 assert hashlib.sha256(path.read_bytes()).hexdigest()==row['file']
 t=e.strips.new_image(name='T1 '+str(f),filepath=str(path),channel=1,frame_start=idx+1,fit_method='ORIGINAL');t.frame_final_duration=1
 summary.append(row)
sc.frame_start=1;sc.frame_end=len(frames)
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(base/'Review/基石少女-V58-急转蹲起与举臂.mp4');r.use_file_extension=True
(base/'Audit/sources-film.json').write_text(json.dumps(summary,indent=1),'utf8')
bpy.ops.render.render(animation=True)
