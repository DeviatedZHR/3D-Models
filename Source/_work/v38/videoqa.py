import cv2,json,numpy as np,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
v=cv2.VideoCapture(str(p/'motion.mp4'))
s=dict(fps=v.get(cv2.CAP_PROP_FPS),count=int(v.get(cv2.CAP_PROP_FRAME_COUNT)),w=int(v.get(cv2.CAP_PROP_FRAME_WIDTH)),h=int(v.get(cv2.CAP_PROP_FRAME_HEIGHT)))
print(s,flush=True)
assert tuple(s.values())==(24.,280,1058,900)
errors=[];delta=[];last=None
for i in range(701,981):
 ok,img=v.read();assert ok,i
 ref=cv2.imread(str(p/'views/motion'/('f%04d.png'%i)),cv2.IMREAD_UNCHANGED)
 a=ref[::4,::4];q=img[13:887:4,288::4]
 px=a[:,:,3]>249
 e=float(np.abs(a[px,:3].astype('f')-q[px,:].astype('f')).mean())
 errors.append(e)
 if last is not None:delta.append(float(cv2.absdiff(q,last).mean()))
 last=q
assert not v.read()[0]
s.update(MAE_opaque_max=max(errors),MAE_opaque_mean=float(np.mean(errors)),peak_step=max(delta),peak_pair=[701+int(np.argmax(delta)),702+int(np.argmax(delta))],sha256=hashlib.sha256((p/'motion.mp4').read_bytes()).hexdigest(),MAE_per_frame=errors)
print('VSE',max(errors),s['peak_pair'],max(delta),flush=True)
assert max(errors)<6.
(p/'videoqa.json').write_text(json.dumps(s,indent=1),'utf8')