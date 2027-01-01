import cv2,json,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;out=p/'refs';out.mkdir(exist_ok=True)
data={}
for k,sec in [(8,[0,1.,2.,2.875,3.58,4.]),(6,[5.6,6.0,6.3,6.5]),(7,[2.,3.,4.])]:
 path=Path(r'C:\Users\asus\Downloads')/('下载 (%d).mp4'%k)
 cap=cv2.VideoCapture(str(path));fps=cap.get(5);N=int(cap.get(7));print(k,N,fps)
 ids=set([round(fps*z)for z in sec]+np.linspace(0,N-1,10,dtype=int).tolist());j=0
 while True:
  ok,im=cap.read()
  if not ok:break
  if j in ids:cv2.imencode('.png',im)[1].tofile(str(out/f'v{k}_{j:03}.png'))
  j+=1
 data[k]={'file':path.name,'fps':fps,'frames_read':j,'frames_total':N,'chosen':sorted(ids),'sha':hashlib.sha256(path.read_bytes()).hexdigest()}
 cap.release()
(p/'refs.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')