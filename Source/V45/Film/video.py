from pathlib import Path
import bpy,sys,json
p=Path(__file__).resolve().parents[1]
for name in sys.argv[sys.argv.index('--')+1:]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;r=s.render;r.fps=24;r.fps_base=1;r.resolution_percentage=100
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
 t=s.sequence_editor_create();r.use_sequencer=True
 files=sorted((p/'Scratch'/name).glob('frame*.jpg'));n=json.loads((p/'Review'/(name+'.json')).read_bytes())['count']
 assert len(files)==n
 item=t.strips.new_image('Edge • Three.js',str(files[0]),channel=1,frame_start=1,fit_method='ORIGINAL')
 for f in files[1:]:item.elements.append(f.name)
 s.frame_start=1;s.frame_end=n;r.resolution_x=1440;r.resolution_y=960;s.frame_set(1)
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(p/('基石少女-V45-'+dict(Probe='追加验证对照',Raw='原始重定向',Pair='全动作同帧对照',Single='独立验证回放',Caps='人体碰撞代理',Switch='连续切换')[name]+'.mp4'))
 bpy.ops.render.render(animation=True)
