from pathlib import Path
import cv2,json,numpy as np,hashlib
p=Path(__file__).resolve().parent
video=next(p.parent.glob('*原速动作对照.mp4'))
cap=cv2.VideoCapture(str(video)); thumb=[];counts=[];old=None
assert abs(cap.get(cv2.CAP_PROP_FPS)-24)<1.e-6
while True:
 ok,img=cap.read()
 if not ok:break
 frame=701+len(counts);assert img.shape==(1128,2528,3)
 vals=[];short=cv2.resize(img[87:1041],(632,238),interpolation=3)
 for i in range(3):
  rgb=img[87:1041,24+i*832:840+i*832]
  mask=(np.max(np.abs(rgb[::4,::4].astype(float)-[74,55,39]),axis=2)>30)
  assert mask.sum()>650,(frame,i,mask.sum())
  delta=None if old is None else float(cv2.absdiff(short,old)[:,i*208+6:i*208+210].mean())
  vals.append((int(mask.sum()),delta))
 old=short;counts.append(vals)
 if frame in [750,844,928,1000,1058,1065,1082,1192]:
  thumb.append(cv2.resize(img,(642,286),interpolation=3))
cap.release()
assert len(counts)==576
a=np.array(counts[1:])[:,:,1];print(len(counts),a.min(axis=0),a.max(axis=0))
cv2.imwrite(str(p/'videoqa.jpg'),np.vstack([np.hstack(thumb[j:j+2]) for j in range(0,8,2)]))
(p/'review_movie.json').write_text(json.dumps(dict(file=video.name,width=2528,height=1128,fps=24,frames=len(counts),sha256=hashlib.sha256(video.read_bytes()).hexdigest(),foreground_count_and_MAD=counts),ensure_ascii=False),encoding='utf8')
