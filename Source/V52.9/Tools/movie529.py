"""Synchronous, silent V52.9 comparison. Blender 5.3 VSE, background CPU only.
Run from an independent staging directory with Review/ and Temp/ref/ populated.
-- preview renders six stills into Temp/movie. -- movie encodes the three 109-frame segments.
"""
from pathlib import Path
import bpy,sys,json,math,hashlib
V=Path(__file__).resolve().parents[1];tmp=V/'Temp/movie';tmp.mkdir(parents=True,exist_ok=True)
R=V/'Review';E=R/'Motion';refs=V/'Temp/ref'
dest=V/'Delivery/基石少女-V52.9-举臂对照.mp4'
args=sys.argv[sys.argv.index('--')+1:]
C=bpy.context;B=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=C.scene;sc.frame_start=1;sc.frame_end=327;r=sc.render
width=1920;height=1080
r.use_sequencer=True;r.use_compositing=False;r.resolution_percentage=100;r.resolution_x=width;r.resolution_y=height
r.use_file_extension=False;r.fps=16;r.fps_base=1;r.engine='CYCLES';sc.cycles.device='CPU'
r.threads_mode='FIXED';r.threads=6
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
ed=sc.sequence_editor_create().strips
normal=B.fonts.load('C:/Windows/Fonts/msyh.ttc')
bold=B.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
def rgb(hex):
 return tuple(int(hex[i:i+2],16)/255 for i in (0,2,4))
def rect(n,a,l,c,x,y,w,h,clr):
 z=ed.new_effect(name=n,type='COLOR',frame_start=a,length=l,channel=c);z.color=rgb(clr);z.blend_type='ALPHA_OVER'
 z.transform.scale_x=w/width;z.transform.scale_y=h/height
 z.transform.offset_x=x+w/2-width/2;z.transform.offset_y=height/2-y-h/2
 return z
def text(n,a,l,c,x,y,size,clr,heavy=False,anchor='CENTER'):
 z=ed.new_effect(name=n,type='TEXT',frame_start=a,length=l,channel=c);z.text=n;z.font=bold if heavy else normal
 z.font_size=size;z.use_shadow=False;z.use_box=False;z.use_outline=False;z.use_bold=False;z.color=(*rgb(clr),1)
 z.location=(x/width,1-y/height);z.anchor_x=anchor;z.anchor_y='CENTER';z.blend_type='ALPHA_OVER'
 return z
def seq(paths,a,c,x,y,siz):
 assert len(paths)==109 and all(p.exists() for p in paths),[p.name for p in paths if not p.exists()]
 z=ed.new_image(name=paths[0].name,filepath=str(paths[0]),frame_start=a,channel=c)
 for p in paths[1:]:z.elements.append(p.name)
 z.frame_final_duration=len(paths);z.blend_type='ALPHA_OVER';z.alpha_mode='STRAIGHT'
 z.transform.scale_x=z.transform.scale_y=siz
 z.transform.offset_x=x-width/2;z.transform.offset_y=height/2-y
 print(z.name,z.frame_final_start,z.frame_final_end,z.frame_duration,len(z.elements),flush=True)
 assert z.frame_final_end==a+109
 return z
def control(f,view):
 g=74-f if 38<=f<=73 else f
 if view=='arms':g=g if g%2 else g-1 if g!=74 else 75
 return R/f'C-{g:03d}-{view}-m.webp'
def source(model,f,view):
 if model=='C':return control(f,view)
 if model=='E2':return E/f'E2-{view}-{f:03d}.webp'
 return refs/f'{model}-{1+3*round((f-1)/3):03d}-f.webp'
def action(f):
 return '双臂上举' if f<34 else '过顶' if f<=40 else '双臂回落' if f<=72 else '单手抬起' if f<85 else '挥手' if f<=100 else '回到垂臂'
ink='162e48';lighter='4c647d';teal='087973';orange='a24d2a'
rect('背景',1,327,1,0,0,width,height,'dce6f0')
rect('顶栏',1,327,2,0,0,width,94,'142d4b')
rect('标签',1,327,3,0,94,width,73,'f8fbfe')
rect('字幕',1,327,4,0,998,width,82,'f8fbfe')
rect('播放进度底',1,327,5,0,990,width,8,'b0c2d4')
text('基石少女    /    V52.9',1,327,6,43,45,39,'e3eef9',True,'LEFT')
text('动作重放    /    无物理模拟',1,327,7,1878,1037,28,lighter,False,'RIGHT')
manifest=[]
for seg,(title,view,models,names,notes) in enumerate([
 ('正面全身    ·    肩部与袖形','frontfull',['C','E2'],[('C3 + D3    /    原绑定',lighter),('E2    /    袖面跟随',teal)],'两版逐帧对照。原绑定的回落段沿用同一轨迹的上举帧，按反序播放。'),
 ('右前 35°    ·    饰件与袖口','arms',['C','E2'],[('C3 + D3    /    原绑定',lighter),('E2    /    袖面跟随',teal)],'E2 逐帧呈现。原绑定特写取最近的奇数帧，回落段按反序播放。'),
 ('参考模型    ·    同向重放','frontfull',['E2','D','X'],[('基石少女    /    E2',teal),('女管理员    /    PMX',ink),('小刻    /    PMX',ink)],'参考每 3 帧取样，保留原骨长。橙色为臂饰，青色为小刻的衣身挂件。')
]):
 a=1+109*seg;count=len(models)
 text(f'{seg+1:02d}   /   03',a,109,8,565,45,34,'7fdfd3',True)
 text(title,a,109,9,755,45,39,'ffffff',True,'LEFT')
 text(notes,a,109,10,41,1037,29,ink,False,'LEFT')
 for idx,(mod,(label,col)) in enumerate(zip(models,names)):
  x=(idx+.5)*width/count
  dim=823/(600 if view=='frontfull' else 536)
  text(label,a,109,11+idx,x,129,33,col,True)
  paths=[source(mod,f,view)for f in range(1,110)]
  seq(paths,a,15+idx,x,578.5,dim)
  manifest.append(dict(section=seg+1,actor=mod,paths=[str(p.relative_to(V))for p in paths]))
  if idx:rect('分隔线',a,109,19+idx,int(idx*width/count)-1,108,2,870,'b0c4d5')
 for f in range(1,110):
  text(action(f),a+f-1,1,22,1530,45,33,'8ce1d6',True)
  text(f'F{f:03d}  /  109',a+f-1,1,23,1877,45,33,'edf6ff',True,'RIGHT')
  rect('进度',a+f-1,1,24,0,990,round(width*f/109),8,'158f8c')
(tmp/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),'utf8')
if 'movie' in args:
 assert not dest.exists(),dest
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='REALTIME'
 r.ffmpeg.audio_codec='NONE';r.ffmpeg.gopsize=16
 r.filepath=str(dest)
 bpy.ops.render.render(animation=True)
 print('FINISH',dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
else:
 r.image_settings.file_format='PNG'
 for ix in [13,37,146,206,255,303]:
  sc.frame_set(ix);r.filepath=str(tmp/f'test{ix}.png');bpy.ops.render.render(write_still=True)

