from pathlib import Path
import numpy as np,json,cv2,hashlib
R=Path(__file__).resolve().parents[1]
p=next((R/'Delivery').glob('*.mp4'))
cap=cv2.VideoCapture(str(p));fps=cap.get(cv2.CAP_PROP_FPS)
n=0;low=1e3;empty=[]
while True:
 ok,im=cap.read()
 if not ok:break
 assert im.shape==(1080,1920,3)
 for i,a in enumerate(np.array_split(im[180:880:6,::6],4 if n<170 else 2,axis=1)):
  low=min(low,float(a.std()))
  if a.std()<12:empty.append([n+1,i])
 n+=1
cap.release()
print(n,fps,low,len(empty),empty[:8]);assert n==340 and fps==15 and not empty
t=dict(empty=empty,checked_panels=1020,frames=n,fps=fps,minimum_std=low,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
print(t);(R/'Audit/video.json').write_text(json.dumps(t),'utf8')
