from pathlib import Path
import hashlib,cv2,json,numpy as np
d=Path(__file__).resolve().parents[1]
f=d/'Review/基石少女-V56-动态实测.mp4'
stream=cv2.VideoCapture(str(f))
assert stream.isOpened()
fps=stream.get(cv2.CAP_PROP_FPS); assert abs(fps-24)<1e-5
n=0;stats=[];prev=None;motion=[];error={}
while True:
 ok,a=stream.read()
 if not ok:break
 assert a.shape==(1200,900,3)
 x=a[::5,::5].astype('f')
 stats.append(float(x.std()))
 if prev is not None:motion.append(float(np.abs(x-prev).mean()))
 prev=x
 if n in {0,37,95,96,159,191,192,245,287,288,335,390,445,446,508,556}:
  img=cv2.imdecode(np.fromfile(d/('Temp/film/Q1-%03d.png'%n),'uint8'),cv2.IMREAD_COLOR)
  error[n]=float(np.abs(a.astype('f')-img).mean())
 n+=1
stream.release()
m=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),width=900,height=1200,fps=fps,frames=n,duration=n/fps,
 min_std=min(stats),peak_delta=max(motion),peak_frame_index=int(np.argmax(motion))+1,
 mean_abs_pixel_difference_to_render=error,stills={i.name:hashlib.sha256(i.read_bytes()).hexdigest()for i in f.parent.glob('*.png')})
print(m)
assert n==557 and m['min_std']>10 and max(error.values())<5.
(d/'Audit/video-Q1.json').write_text(json.dumps(m,indent=2,ensure_ascii=False),'utf8')
