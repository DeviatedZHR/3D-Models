from pathlib import Path
import bpy,sys
base=Path(__file__).resolve().parents[1];d=base/'Temp/compare'
sc=bpy.context.scene;e=sc.sequence_editor_create();r=sc.render
r.resolution_x=1124;r.resolution_y=736;r.resolution_percentage=100
r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequencer_colorspace_settings.name='sRGB';r.fps=24
N=86
back=e.strips.new_effect(name='Ink',type='COLOR',channel=1,frame_start=1,length=N);back.color=(.058,.112,.186)
for idx in range(N):
 for name,at,x,ch in [('L1',max(70,min(idx+59,114)),-282,2),('M1',180+idx,282,3)]:
  path=d/(name+'-%03d.png'%at)
  assert path.is_file(),path
  t=e.strips.new_image(name=name+str(idx),filepath=str(path),channel=ch,frame_start=idx+1,fit_method='ORIGINAL')
  t.frame_final_duration=1;t.transform.offset_x=x;t.transform.offset_y=-32;t.blend_type='ALPHA_OVER'
for label,loc,ch,col in [('L1   /   ORIGINAL',.25,4,(.85,.88,.93,1)),('M1   /   MOCAP',.75,5,(1,.86,.61,1))]:
 t=e.strips.new_effect(name=label,type='TEXT',channel=ch,frame_start=1,length=N)
 t.text=label;t.font_size=28;t.color=col;t.location=(loc,.9565);t.use_shadow=False;t.blend_type='ALPHA_OVER'
sc.frame_start=1;sc.frame_end=N
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(base/'Review/基石少女-V55.4-挥手动态对照.mp4');r.use_file_extension=True
bpy.ops.render.render(animation=True)
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';sc.frame_set(30)
r.filepath=str(base/'Temp/compare-proof.png');bpy.ops.render.render(write_still=True)
