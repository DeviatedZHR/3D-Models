"""Encode a measured URP sequence, retaining 24 Hz. Run with Blender -b --factory-startup -P EncodeCapture.py -- <Capture-*>."""
import sys,bpy,json,hashlib,struct
from pathlib import Path
capture=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert (capture/'Complete.txt').read_text().strip().endswith('576 / 24Hz')
assert (capture/'Session.txt').is_file()
files=[capture/'Sequence'/f'C_{f:04d}.png' for f in range(701,1277)]
checks={}
for file in files:
 b=file.read_bytes()
 if b[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',b[16:24])!=(816,954):raise ValueError(file)
 checks[file.name]=hashlib.sha256(b).hexdigest()
if len(set(checks.values()))<550:raise ValueError('Repeated frames. Check original capture first.')
(capture/'CaptureHashes.json').write_text(json.dumps(checks,indent=1))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.frame_start=1;sc.frame_end=576;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.sequencer_colorspace_settings.name='sRGB'
r=sc.render;r.fps=24;r.fps_base=1;r.resolution_x=816;r.resolution_y=954;r.resolution_percentage=100;r.use_sequencer=True
strip=sc.sequence_editor_create().strips.new_image('Unity capture',str(files[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
for f in files[1:]:strip.elements.append(f.name)
assert strip.frame_final_duration==576
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(capture/'Keystone41-URP-24fps.mp4');bpy.ops.render.render(animation=True)
