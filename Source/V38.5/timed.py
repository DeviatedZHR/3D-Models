"""Clocked decode QC. Chapter cuts excluded from interframe change statistics. No drops, repeat only in A."""
import cv2,numpy as np,json,time
from pathlib import Path
p=Path(__file__).resolve().parent
def review(speed,intervals):
 v=cv2.VideoCapture(str(p/'ABC.mp4'));output=[]
 for a,b in intervals:
  v.set(1,a-1);last=None;seq=[]
  t0=time.perf_counter()
  for fr in range(a,b+1):
   ok,img=v.read();assert ok
   q=cv2.cvtColor(img[100:770,1005:1479],cv2.COLOR_BGR2GRAY)
   time.sleep(max(0,t0+(fr-a)/24/speed-time.perf_counter()))
   if last is not None and fr not in [156,222,293,352]:
    err=cv2.absdiff(q,last);seq.append([fr,round(float(err.mean()),3),round(float((err>30).mean()),4)])
   last=q
  output.append(dict(first=a,last=b,elapsed_s=round(time.perf_counter()-t0,3),most_change=max(seq,key=lambda x:x[1]),least_change=min(seq,key=lambda x:x[1]),frame_changes=seq))
  print(speed,a,b,output[-1]['elapsed_s'],output[-1]['most_change'],flush=True)
 v.release();return output
r={'1x':review(1,[(1,398)]),'0.25x':review(.25,[(56,64),(70,77),(203,214),(245,263),(317,342),(356,380)])}
(p/'timed.json').write_text(json.dumps(r,indent=1),'utf8')