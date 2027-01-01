from pathlib import Path
import cv2, numpy as np, json,hashlib
p=Path(__file__).resolve().parent
v=cv2.VideoCapture(str(p/'motion.mp4'))
fps=v.get(cv2.CAP_PROP_FPS)
frames=int(v.get(cv2.CAP_PROP_FRAME_COUNT))
assert fps==24 and frames==460,(fps,frames)
Q=[]
for f in range(701,1161):
 ok,img=v.read();assert ok and img.shape==(1040,1600,3),f
 if f in (701,718,802,835,866,931,959,960,961,964,980,981,1016,1094,1160):cv2.imwrite(str(p/('decode%d.png'%f)),img)
 stats=[f]
 for j,folder in enumerate([(p.parent/'v38/views/motion' if f<=980 else p/'views/motionfixed'),p/'views/motionfinal']):
  path=folder/f'f{f:04d}.png'
  src=cv2.imread(str(path),-1);assert src is not None and src.shape==(874,770,4),f
  px=src[::4,::4,3]>247
  x=15+800*j
  out=img[100:974:4,x:x+770:4]
  assert px.sum()>1500,f
  e=np.mean(np.abs(src[::4,::4,:3][px].astype('f')-out[px].astype('f')))
  stats.append(round(float(e),3))
 Q.append(stats)
print(frames,fps,np.max(Q,axis=0),np.mean(Q,axis=0),flush=True)
assert not v.read()[0];v.release()
(p/'videoqa.json').write_text(json.dumps({'fps':fps,'frames':frames,'sha256':hashlib.sha256((p/'motion.mp4').read_bytes()).hexdigest(),'opaque_mae_f_L_R':Q}))
assert np.max(Q,axis=0)[1:].max()<6
