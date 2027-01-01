from pathlib import Path
import cv2 as cv,json,numpy as np,hashlib
root=Path(__file__).resolve().parents[1];cv.setNumThreads(1)
report={}
for name,n in [('全片修正开关对照',673),('接触慢放',159),('网页互动实录',360),('银发与光羽环拍',288)]:
 file=root/f'基石少女-V44-{name}.mp4'
 v=cv.VideoCapture(str(file));assert v.isOpened()
 fps=v.get(cv.CAP_PROP_FPS);assert abs(fps-24)<.01
 width=int(v.get(cv.CAP_PROP_FRAME_WIDTH));height=int(v.get(cv.CAP_PROP_FRAME_HEIGHT));ds=[];sds=[];f=0
 while True:
  ok,frame=v.read()
  if not ok:break
  x=cv.cvtColor(cv.resize(frame,(192,136),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
  sds.append(float(x.std()))
  if f:ds.append(float(cv.absdiff(x,prev).mean()))
  prev=x;f+=1
 v.release();assert f==n and min(sds)>3
 report[name]=dict(width=width,height=height,fps=fps,frames=f,minContrast=min(sds),jump=float(max(ds)),peakAt=int(np.argmax(ds)+1),size=file.stat().st_size,sha=hashlib.sha256(file.read_bytes()).hexdigest())
 print(name,f,report[name]['peakAt'])
(root/'Review/films.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')