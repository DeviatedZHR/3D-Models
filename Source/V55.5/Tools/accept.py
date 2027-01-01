"""Reopen audit receipts, decode both videos, compare encoded image samples and embedded bytes."""
import json,hashlib,re,base64,sys
from pathlib import Path
import numpy as np,cv2
b=Path(__file__).resolve().parents[1];d=b/'Review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def data(stem):return json.loads((b/'Audit'/(stem+'.json')).read_bytes())
verify=data('verify-N1');old=data('inherit');eyes=data('eyes-N1');steps=data('check-N1')
blend=sha(b/'Blender/基石少女-V55.5-N1.blend')
assert old['files']==['723c8b6de0183193340831956a106a845cddee58869e484ef20de10667e450b1',blend]
assert steps['sha256']==eyes['input_sha256']==verify['file_sha256']==blend
assert verify['checks_ok'] and not verify['mesh_comparison']['changed'] and old['changed']==[]
assert len(old['M1'])==175 and old['M1']==old['N1'] and steps['n']==172 and steps['step']==1
summary=steps['summary']
assert not summary['hits'] and not summary['airborne']
for s in 'LR':
 assert not summary[s]['under_floor_gt_1mm'] and summary[s]['peak_knee_delta'][0]<8
 assert summary[s]['slide_max'][1][0]<.08
assert sum(len(summary[s]['ground'])-1 for s in 'LR')==5
source=data('source')
assert sha(Path(source['file']))==source['sha']
print('Reopen and gait PASS',verify['mesh_comparison'],len(steps['pairs']),flush=True)
def video(name,folder,N,w,h):
 f=d/('基石少女-V55.5-'+name+'.mp4');cap=cv2.VideoCapture(str(f));assert cap.isOpened()
 assert int(cap.get(5))==24 and int(cap.get(3))==w and int(cap.get(4))==h
 last=None;diffs=[];i=0;quality=[]
 while True:
  ok,frame=cap.read()
  if not ok:break
  assert frame.std()>15
  comp=frame[::5,::5]
  if last is not None:diffs.append(float(cv2.absdiff(comp,last).mean()))
  last=comp.copy()
  sample=b/'Temp'/folder/('N1-%03d.png'%i)
  if (i%10==0 or i==N-1) and sample.exists():
   q=cv2.imdecode(np.fromfile(str(sample),np.uint8),cv2.IMREAD_COLOR)
   quality.append(float(cv2.absdiff(q,frame).mean()))
  i+=1
 cap.release()
 assert i==N and np.median(diffs)>.1
 if quality:assert max(quality)<5
 print(name,i,'frames',np.round([min(diffs),np.median(diffs),max(diffs)],2),'samples',len(quality),flush=True)
 return dict(frames=N,size=[w,h],fps=24,sha256=sha(f),maximum_reference_error=max(quality) if quality else None)
side=video('步行固定机位','side',80,1280,720)
if '--side' in sys.argv:sys.exit()
main=video('走近与挥手','film',172,900,1200)
shots=data('camera-N1-100')
assert len(shots)==172 and all(i+360==row[1] for i,row in enumerate(shots))
html=d/'基石少女-V55.5-动作预览.html'
streams=re.findall(r'data:video/mp4;base64,([a-zA-Z0-9+/=]+)',html.read_text('utf8'))
assert len(streams)==2 and [hashlib.sha256(base64.b64decode(t)).hexdigest() for t in streams]==[main['sha256'],side['sha256']]
result=dict(blend=blend,old=old['files'][0],m1_unchanged=len(old['M1']),source=source,summary=summary,mesh=verify['mesh_comparison'],side=side,main=main,viewer=sha(html))
receipt=b/'Audit/accept-N1.json'
if (side['maximum_reference_error'] and main['maximum_reference_error']) or not receipt.exists():
 receipt.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
print('PASS N1 both streams and preview')
