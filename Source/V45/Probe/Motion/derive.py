"""Apply the frozen V45 transfer to the three pre-declared reserve ranges only."""
import sys,hashlib,json,subprocess
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
old=here.parents[1]/'Motion'
sys.path.insert(0,str(old));sys.dont_write_bytecode=True
from retarget import prepare
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_bytes())
assert sha(old/'split.lock.json')=='b53b0343058a3272f2be37695042ad04ba2da7c2647901eb3ea1749b6d06158c'
assert sha(old/'clips.json')=='cff90d1eb051834cb9b0740e2845a7e837da6bb2f05ca9e97fae89fa26345eef'
class Workspace:
 def __truediv__(self,name):
  assert name in ('control','sources')
  return old/name if name=='sources'else here/name
lock=read(old/'split.lock.json')
res=[dict(c,split='holdout')for c in lock if c['split']=='reserve']
assert [c['id'] for c in res]==['plain','seat2','speed2']
for c in res:
 for z in lock:
  if z['split']!='reserve' and z['source']==c['source']:
   assert z['inclusive'][1]<c['inclusive'][0] or z['inclusive'][0]>c['inclusive'][1]
rows=[prepare(c,Workspace())for c in res]
(here/'clips.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
subprocess.run([sys.argv[1],'--factory-startup','-b','-t','6','--disable-autoexec','--python-exit-code','1','-P',str(old/'export.py'),'--','--output',str(here)],check=True)
for c,row in zip(res,rows):
 path=here/(c['id']+'.bin')
 x=np.fromfile(path,'<f4').reshape(row['frames'],156,7)
 assert np.isfinite(x).all()
 c['raw_sha256']=sha(path)
 c['max_quaternion_length_error']=float(np.max(abs(np.linalg.norm(x[:,:,:4].astype(float),axis=-1)-1)))
 assert c['max_quaternion_length_error']<1e-6
 c['output_frames']=len(x)
 c['output_fps']=row['fps']
 c['same_source_as']=[x['id'] for x in lock if x['source']==c['source'] and x['split']!='reserve']
print('done',sum(c['frames'] for c in rows))
(here/'manifest.json').write_text(json.dumps(dict(frozen={k:sha(old/k)for k in ('clips.json','split.lock.json','retarget.py','export.py','bvh385.py')},additional_holdout=res),ensure_ascii=False,indent=1),'utf8')
