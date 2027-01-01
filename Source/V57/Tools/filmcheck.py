from pathlib import Path
import hashlib,sys,cv2,json,numpy as np
d=Path(__file__).resolve().parents[1]
history='history' in sys.argv
prefix,expect,title=('H',144,'历史动作复测')if history else ('S1',392,'转向落座与招呼')
f=d/('Review/基石少女-V57-'+title+'.mp4')
stream=cv2.VideoCapture(str(f))
assert stream.isOpened()
fps=stream.get(cv2.CAP_PROP_FPS); assert abs(fps-24)<1e-5
n=0;stats=[];prev=None;motion=[];error={}
while True:
 ok,a=stream.read()
 if not ok:break
 assert a.shape==(1080,810,3)
 x=a[::5,::5].astype('f')
 stats.append(float(x.std()))
 if prev is not None:motion.append(float(np.abs(x-prev).mean()))
 prev=x
 if n in {0,12,20,25,46,52,53,68,79,80,81,82,125,143,152,175,196,218,230,231,250,272,309,348,391}:
  path=d/('Temp/film/'+prefix+'-%03d.png'%n)
  if history and (d/'Temp/wide'/path.name).is_file():path=d/'Temp/wide'/path.name
  img=cv2.imdecode(np.fromfile(path,'uint8'),cv2.IMREAD_COLOR)
  error[n]=float(np.abs(a.astype('f')-img).mean())
 n+=1
stream.release()
m=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),width=810,height=1080,fps=fps,frames=n,duration=n/fps,
 min_std=min(stats),peak_delta=max(motion),peak_frame_index=int(np.argmax(motion))+1,
 mean_abs_pixel_difference_to_render=error,stills={i.name:hashlib.sha256(i.read_bytes()).hexdigest()for i in f.parent.glob('*.png')})
print(m)
assert n==expect and m['min_std']>10 and max(error.values())<5.
(d/('Audit/video-'+prefix+'.json')).write_text(json.dumps(m,indent=2,ensure_ascii=False),'utf8')
