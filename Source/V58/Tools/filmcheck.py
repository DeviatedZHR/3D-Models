"""Read the encoded movie and verify all decoded frames against the corresponding Cycles render."""
from pathlib import Path
import hashlib,json,cv2,numpy as np
d=Path(__file__).resolve().parents[1]
f=d/'Review/基石少女-V58-急转蹲起与举臂.mp4'
stream=cv2.VideoCapture(str(f))
assert stream.isOpened()
fps=stream.get(cv2.CAP_PROP_FPS);assert abs(fps-24)<1e-5
frames=list(range(3750,4015))+list(range(4279,4322))
n=0;stats=[];prev=None;motion=[];error={}
while True:
 ok,a=stream.read()
 if not ok:break
 assert a.shape==(1008,756,3)
 x=a[::5,::5].astype('f')
 stats.append(float(x.std()))
 if prev is not None:motion.append(float(np.abs(x-prev).mean()))
 prev=x
 p=d/('Temp/film/'+str(frames[n])+'.png')
 img=cv2.imdecode(np.fromfile(p,'uint8'),cv2.IMREAD_COLOR)
 error[frames[n]]=float(cv2.absdiff(a,img).mean())
 n+=1
stream.release()
m=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),width=756,height=1008,fps=fps,frames=n,duration=n/fps,min_std=min(stats),peak_delta=max(motion),peak_frame_index=int(np.argmax(motion))+1,mean_abs_pixel_difference_to_render=error)
print(n,fps,m['peak_frame_index'],min(stats),max(error.values()))
assert n==len(frames) and m['min_std']>10 and max(error.values())<5.
(d/'Audit/video.json').write_text(json.dumps(m,indent=2,ensure_ascii=False),'utf8')
