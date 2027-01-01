from pathlib import Path
import numpy as np,json,cv2,hashlib
R=Path(__file__).resolve().parents[1]
p=R/'Delivery/基石少女-V53.1-动作对比.mp4'
assert b'avc1' in p.read_bytes() and b'soun' not in p.read_bytes()
cap=cv2.VideoCapture(str(p));fps=cap.get(cv2.CAP_PROP_FPS)
cv2.setNumThreads(2)
iou=[];n=0;low=1e3;empty=[]
while True:
 ok,im=cap.read()
 if not ok:break
 assert im.shape==(1080,1920,3)
 for i,a in enumerate(np.array_split(im[180:880:6,::6],4,axis=1)):
  x0=480*i+2
  crop=im[231:881,x0:x0+476]
  fg=cv2.inRange(crop,(178,181,178),(255,255,255))==0
  src=cv2.imread(str(R/f'Review/Film/{("Q0","Q1","D","X")[i]}-{n+1}.webp'),cv2.IMREAD_UNCHANGED)
  mask=cv2.resize(src[:,:,3],(476,650))>127
  iou.append(float(np.count_nonzero(fg&mask)/np.count_nonzero(fg|mask)))
  low=min(low,float(a.std()))
  if a.std()<12:empty.append([n+1,i])
 n+=1
cap.release()
print(n,fps,low,len(empty),empty[:8]);assert n==170 and fps==15 and not empty
print('silhouette IoU',min(iou),np.mean(iou));assert min(iou)>.91
t=dict(min_iou=min(iou),mean_iou=float(np.mean(iou)),empty=empty,checked_panels=680,frames=n,fps=fps,minimum_std=low,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
print(t);(R/'Audit/video531.json').write_text(json.dumps(t),'utf8')
