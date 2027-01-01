"""Use the same Blender VSE assembly as OpenCloth541B/film.py. Silent, full speed."""
from pathlib import Path
import bpy,sys
base=Path(__file__).resolve().parents[1];d=base/'Temp'/'motion'
choice='H2' if 'H2' in sys.argv else 'C1'
sc=bpy.context.scene;e=sc.sequence_editor_create();r=sc.render
r.resolution_x=1400;r.resolution_y=928;r.resolution_percentage=100
r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequencer_colorspace_settings.name='sRGB';r.fps=24
bold=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc');regular=bpy.data.fonts.load('C:/Windows/Fonts/msyh.ttc')
def text(name,msg,ch,x,y,size,col=(.915,.944,1,1),b=False):
 t=e.strips.new_effect(name=name,type='TEXT',channel=ch,frame_start=1,length=96)
 t.text=msg;t.font=bold if b else regular;t.font_size=size;t.color=col;t.anchor_x='LEFT';t.anchor_y='CENTER';t.location=(x/r.resolution_x,y/r.resolution_y)
k=e.strips.new_effect(name='Backdrop',type='COLOR',channel=1,frame_start=1,length=96)
k.color=(.059,.097,.162)
text('left','V54.1-B1     定档版',4,18,885,29,b=True)
text('right','V55-'+choice+'      脸发候选',5,706,885,29,(.54,.91,.855,1),True)
text('title','基石少女     /     视线与眨眼',6,1050,884,23,(.775,.847,.979,1))
text('base','同机位、同光照     ·     挥手片段叠加表情测试     /     镜头环绕',7,18,32,20,(.777,.84,.923,1))
text('fps','CYCLES      /      24 FPS',8,1135,32,20,(.777,.84,.923,1))
for idx in range(96):
 for ch,tag,dx in [(2,'B1',-345),(3,choice,345)]:
  path=d/(tag+'-%03d.png'%idx)
  assert path.is_file()
  t=e.strips.new_image(name=tag+str(idx),filepath=str(path),channel=ch,frame_start=idx+1,fit_method='ORIGINAL')
  t.frame_final_duration=1;t.transform.offset_x=dx;t.transform.offset_y=-7
sc.frame_start=1;sc.frame_end=96
assert (base/'Audit/performance-B1.json').read_bytes()==(base/('Audit/performance-'+choice+'.json')).read_bytes()
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.filepath=str(base/('Review/02-眼神与眨眼对照.mp4' if choice=='C1' else 'Review/基石少女-V55-H2-动态对照.mp4'));r.use_file_extension=True
bpy.ops.render.render(animation=True)
