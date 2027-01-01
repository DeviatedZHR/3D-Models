"""Build a silent side-by-side movie from actual Cycles frames with Blender VSE."""
from pathlib import Path
import bpy,sys
root=Path(__file__).resolve().parent;d=root/'Views';tag='T3'
sc=bpy.context.scene;e=sc.sequence_editor_create();r=sc.render
r.resolution_x=1352;r.resolution_y=944;r.resolution_percentage=100
r.use_sequencer=True;r.use_compositing=False;r.film_transparent=False
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequencer_colorspace_settings.name='sRGB';r.fps=24
bold=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc');regular=bpy.data.fonts.load('C:/Windows/Fonts/msyh.ttc')
def text(name,msg,start,end,ch,x,y,size,col=(.92,.96,1,1),b=False):
 t=e.strips.new_effect(name=name,type='TEXT',channel=ch,frame_start=start,length=end-start)
 t.text=msg;t.font=bold if b else regular;t.font_size=size;t.color=col;t.anchor_x='LEFT';t.anchor_y='CENTER';t.location=(x/r.resolution_x,y/r.resolution_y)
 return t
def background(n):
 k=e.strips.new_effect(name='Backdrop',type='COLOR',channel=1,frame_start=1,length=n-1)
 k.color=(.055,.108,.162)
 text('left','B1   /   头颈修正定档版',1,n,4,26,846,22)
 text('right','T3   /   衣料动态试验',1,n,5,685,846,22,(.48,.92,.81,1))
 text('id','基石少女     V54.1',1,n,6,1088,898,23,(.68,.79,.9,1))
 text('base','同机位实渲    ·    Blender Cycles    /    24 fps',1,n,7,26,33,18,(.68,.79,.9,1))
def pair(frame,start,span):
 for ch,label,dx in [(2,'B1',-333),(3,tag,333)]:
  path=d/(label+'-f%03d.webp'%frame)
  assert path.is_file(),path
  t=e.strips.new_image(name=label+str(start),filepath=str(path),channel=ch,frame_start=start,fit_method='ORIGINAL')
  t.frame_final_duration=span;t.transform.offset_x=dx;t.transform.offset_y=-58/2
def segment(ix,label,a,b,start,slow):
 spans=[3 if slow else 1]*(b-a+1)
 spans[0]+=5;spans[-1]+=10
 if not slow:spans[0]+=9
 stop=start+sum(spans)
 text('scene',str(ix).zfill(2)+'     '+label,start,stop,8,25,899,32,(.98,.99,1,1),True)
 text('rate',('慢放   × 1/3' if slow else '原速   × 1')+'      F%03d — F%03d'%(a,b),start,stop,9,1036,34,19,(.52,.9,.86,1))
 for i,n in enumerate(spans):pair(i+a,start,n);start+=n
 return start
preview='test' in sys.argv
n=1
for i,(label,a,b) in enumerate([('抬臂时的肩袖牵拉',23,51),('缎带随动作摆动',56,80),('迈步、坐下与起身',123,171)],1):
 for slow in [False,True]:
  n=segment(i,label,a,b,n,slow)
  if preview:break
 if preview:break
background(n);sc.frame_start=1;sc.frame_end=n-1
print('frames',n-1,flush=True)
if preview:
 r.image_settings.file_format='WEBP';r.filepath=str(d/'proof.webp');sc.frame_set(23);bpy.ops.render.render(write_still=True)
else:
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(root/'基石少女-V54.1-B1-衣料动态对比.mp4');r.use_file_extension=True
 bpy.ops.render.render(animation=True)