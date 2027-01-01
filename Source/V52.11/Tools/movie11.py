from pathlib import Path
import bpy,sys,json,math,hashlib
V=Path(__file__).resolve().parents[1];tmp=V/'Temp/movie';tmp.mkdir(parents=True,exist_ok=True)
R=V/'Review';E=R/'Motion';refs=V/'Temp/ref'
dest=V/'Delivery/基石少女-V52.11-连续形变对比.mp4'
args=sys.argv[sys.argv.index('--')+1:]
C=bpy.context;B=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=C.scene;sc.frame_start=1;sc.frame_end=510;r=sc.render
width=1920;height=1080
r.use_sequencer=True;r.use_compositing=False;r.resolution_percentage=100;r.resolution_x=width;r.resolution_y=height
r.use_file_extension=False;r.fps=15;r.fps_base=1;r.engine='CYCLES';sc.cycles.device='CPU'
r.threads_mode='FIXED';r.threads=4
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
 assert len(paths)==170 and all(p.exists() for p in paths),[p.name for p in paths if not p.exists()]
 z=ed.new_image(name=paths[0].name,filepath=str(paths[0]),frame_start=a,channel=c)
 for p in paths[1:]:z.elements.append(p.name)
 z.frame_final_duration=len(paths);z.blend_type='ALPHA_OVER';z.alpha_mode='STRAIGHT'
 z.transform.scale_x=z.transform.scale_y=siz
 z.transform.offset_x=x-width/2;z.transform.offset_y=height/2-y
 print(z.name,z.frame_final_start,z.frame_final_end,z.frame_duration,len(z.elements),flush=True)
 assert z.frame_final_end==a+170
 return z

def action(f):
 return '双臂上举' if f<34 else '过顶' if f<=40 else '双臂回落' if f<=72 else '单臂招手' if f<=100 else '复位' if f<=110 else '屈肘' if f<=120 else '交臂' if f<=130 else '迈步' if f<=140 else '屈膝' if f<=150 else '坐下' if f<=160 else '起身'
ink='172e47';light='4f6882';teal='077573'
rect('纸面',1,510,1,0,0,width,height,'ebf0f5')
rect('顶栏',1,510,2,0,0,width,96,'142d49')
rect('标签',1,510,3,0,96,width,76,'fbfdff')
rect('字幕',1,510,4,0,947,width,133,'fbfdff')
rect('进度底',1,510,5,0,940,width,7,'c2d4da')
text('基石少女   /   V52.11',1,510,6,40,47,37,'effaff',True,'LEFT')
text('衣片边长   /   相对垂臂姿态',1,510,7,44,982,26,light,True,'LEFT')
for i,(color,word)in enumerate([('407d98','≤ 1.12 倍'),('39b7a2','1.12 – 1.25'),('fbd675','1.25 – 1.5'),('f38d41','1.5 – 2'),('df393d','≥ 2 倍'),('7e8ea0','其余表面')]):
 x=503+i*235
 rect('色阶',1,510,26+i,x,971,26,26,color)
 text(word,1,510,32+i,x+39,982,26,ink,False,'LEFT')
labels={'A0':'A0   原版衣裙','A3':'A3   原参考骨段','B1':'B1   直接试穿','B2':'B2   腰胯适配','B3':'B3   全身适配','D':'女管理员','X':'小刻'}
for seg,(title,models,desc)in enumerate([
 ('对照与试穿',['A0','A3','B1'],'比较髋高、腰线和裙摆。A0 与 A3 保留原有动作，起身过渡中的落地偏差也保留。'),
 ('三套候选',['B1','B2','B3'],'B2 调整腰胯体表。B3 校准四肢与脊柱，调整裙片跟随和侧腰提拉，关注抬臂时的腋下与坐姿裙片。'),
 ('参考骨架',['D','B3','X'],'参考角色采用原 PMX 蒙皮并重定向 A0 的测试动作。红色表示三角形至少有一条有效边达到两倍原长。')]):
 a=1+seg*170
 text(f'0{seg+1}    /    03',a,170,8,602,47,32,'88ded8',True)
 text(title,a,170,9,764,47,39,'ffffff',True,'LEFT')
 text(desc,a,170,10,43,1040,25,ink,False,'LEFT')
 text('姿态重放    /    无物理解算',a,170,11,1875,1040,24,light,False,'RIGHT')
 for j,k in enumerate(models):
  x=(j+.5)*640
  text(labels[k],a,170,12+j,x,133,34,teal if k=='B3'else ink,True)
  paths=[R/'Film'/f'{k}-{i}.webp' for i in range(1,171)]
  seq(paths,a,15+j,x,556,758/450)
  if j:rect('标尺',a,170,18+j,j*640,120,2,790,'c4d4df')
 for f in range(1,171):
  text(action(f),a+f-1,1,22,1458,47,32,'91e3db',True)
  text(f'F{f:03d}  /  170',a+f-1,1,23,1875,47,32,'effaff',True,'RIGHT')
  rect('进度',a+f-1,1,24,0,940,round(width*f/170),7,'188781')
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
 for ix in [207,330,425]:
  sc.frame_set(ix);r.filepath=str(tmp/f'test{ix}.png');bpy.ops.render.render(write_still=True)
