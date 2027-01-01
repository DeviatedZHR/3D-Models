import bpy,sys
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;r=s.render;r.resolution_x=1500;r.resolution_y=860;r.resolution_percentage=100;r.fps=24;r.fps_base=1.0
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
s.frame_start=1;s.frame_end=int(sys.argv[-1]);seq=s.sequence_editor_create();r.use_sequencer=True

import json
A=json.loads((v/'spansA.json').read_text());BC=json.loads((v/'spans.json').read_text())
ref=[];cursor=1
def put(names,ch,x,begin):
 f=v/names[0];strip=seq.strips.new_image(str(f.parent.name)+f.name, str(f),channel=ch,frame_start=begin,fit_method='ORIGINAL')
 for n in names[1:]:
  item=v/n;assert item.is_file() and item.parent==f.parent,n;strip.elements.append(item.name)
 strip.blend_type='ALPHA_OVER';strip.transform.offset_x=x;strip.transform.offset_y=-5
 assert strip.frame_final_duration==len(names)
def frameset(k,j,i):
 folder=('A','B','C')[j]
 if j<2 and k=='wave':folder+='full'
 if j==2 and (k=='walk' or 941<=i<=947):folder='Cpass'
 return 'views/%s/f%04d.png'%(folder,i)
for q,k in enumerate(['walk','wave','bow','sit','rise']):
 lo,hi=BC[k];count=hi-lo+1;start,end=A[k];n=end-start+1
 for state,offset,length in ((0,0,n),(1,n,count-n)):
  if not length:continue
  slate=seq.strips.new_image('ch'+str(q)+str(state),str(v/'cards'/f'{q}-{state}.png'),channel=1,frame_start=cursor+offset,fit_method='ORIGINAL')
  slate.frame_final_duration=length
 paths=[[frameset(k,0,min(start+t,end)),frameset(k,1,lo+t),frameset(k,2,lo+t)] for t in range(count)]
 for j in range(3):
  i=0
  while i<count:
   h=i+1
   while h<count and Path(paths[h][j]).parent==Path(paths[i][j]).parent:h+=1
   put([r[j]for r in paths[i:h]],j+2,(j-1)*492,cursor+i)
   i=h
 ref.extend(paths)
 cursor+=count
assert cursor==399
(v/'cut.json').write_text(json.dumps(ref,indent=1))
s.frame_set(1)
r.use_file_extension=True
if s.frame_end<5:
 r.image_settings.file_format='PNG';r.filepath=str(v/'slate.png');bpy.ops.render.render(write_still=True)
else:
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
 r.filepath=str(v/('ABC.mp4' if s.frame_end==398 else 'preview.mp4'))
 bpy.ops.render.render(animation=True)
