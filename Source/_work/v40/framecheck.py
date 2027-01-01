from pathlib import Path
import json,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).resolve().parent
v=cv2.VideoCapture(str(p/'main.mp4'));assert v.isOpened()
cut=json.loads((p/'cut.json').read_text())
assert int(v.get(7))==len(cut)==576 and int(v.get(5))==24
report=dict(fps=24,size=[1502,860],frames=576,samples=[],chapters={'wave':19,'bow':113,'sit':200,'sitidle':265,'rise':329,'walk':392})
cv2.setNumThreads(1)
def compare(arg):
 i,im=arg
 row=[]
 for name,x in zip(cut[i],[22,514,1006]):
  src=cv2.imread(str(p.parent/name),-1)
  mask=src[:,:,3]>=250
  rgb=src[:,:,:3]
  view=im[100:770,x:x+474]
  diff=cv2.absdiff(rgb,view)
  mae=float(np.mean(cv2.mean(diff,mask.astype(np.uint8))[:3]))
  yy,xx=np.where(mask)
  row.append([round(mae,4),int(yy.min()),int(669-yy.max()),int(xx.min()),int(473-xx.max())])
 return row
with ThreadPoolExecutor(max_workers=4)as pool:
 for i in range(0,len(cut),12):
  rows=[]
  for j in range(i,min(i+12,len(cut))):
   ok,im=v.read();assert ok and im.shape==(860,1502,3)
   rows.append((j,im))
  report['samples'].extend(list(pool.map(compare,rows)))
assert not v.read()[0]
a=np.array(report['samples'])
report['peak_rgb_mae']=np.max(a[:,:,0],0).tolist();report['avg_mae']=np.mean(a[:,:,0],0).round(3).tolist()
report['top_bot_left_right_min']=np.min(a[:,:,1:],0).astype(int).tolist()
print({k:v for k,v in report.items() if k!='samples'})
(p/'framecheck.json').write_text(json.dumps(report,indent=1),'utf8')
assert a[:,:,0].max()<7 and a[:,:,1:3].min()>0