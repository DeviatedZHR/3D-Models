"""Post-freeze two-recording rerun in V48/Scratch/Blind/Fresh. No networking or in-place writes."""
from pathlib import Path
from datetime import datetime, timezone
import json, subprocess, hashlib, shutil, os, sys, argparse, traceback
import numpy as np
P=Path(__file__).resolve().parent
Q=P.parent
W=Q/'Scratch/Blind/Fresh'
sys.dont_write_bytecode=True
sys.path.insert(0,str(Q/'Motion'))
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,d):
 with p.open('x',encoding='utf8')as f:json.dump(d,f,indent=1,ensure_ascii=False)
def run(args,base,log):
 env={**os.environ,'NUMBA_CACHE_DIR':str(base/'cache'),'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'}
 with log.open('ab')as f:
  f.write((stamp()+' '+str(args)+'\n').encode())
  subprocess.run([sys.executable,'-B',*map(str,args)],cwd=base,stdout=f,stderr=subprocess.STDOUT,env=env,check=True)
def freeze():
 s=Q/'Release/frozen.json'
 if sha(s)!='c6be319effddf05f0b9a67afdb5f397052aa41dcfab4f80b6ac74476f76ed574':
  raise ValueError('Unrecognized freeze manifest')
 keys=json.loads(s.read_bytes())['fileSHA256']
 for k,h in keys.items():
  if sha(Q/k)!=h:raise ValueError('Frozen dependency changed: '+k)
 return keys
def validate(src,old):
 from bvh385 import Bvh
 from retarget import mapping
 b=Bvh(src)
 if b.sha in old:raise ValueError('Previously used recording')
 if b.mode!='cmu' or abs(1/b.dt-120.)>.1 or b.count<12 or 'LHipJoint' not in b.names:raise ValueError('Expected CMU 2010 MotionBuilder BVH, 120Hz')
 ix=mapping(b)
 p,_=b.fk(0,1)
 for label in 'LR':
  shoulder,hand=p[0,ix['arm'+label]],p[0,ix['hand'+label]]
  axis=hand-shoulder
  if abs(axis[0])<.90*np.linalg.norm(axis):raise ValueError('Calibration T sample missing')
 return dict(sha256=b.sha,native_fps=1/b.dt,channels=b.raw.shape[1],joints=b.names,interval=[1,b.count-1])
def inspect(lab,k):
 # This folder is the independent single-clip output, copied without old tracks.
 from parity import measure
 (lab/'Check').mkdir()
 save(lab/'Check/clips.json',[])
 for folder in ['Quality','QA','Validation']:
  d=lab/folder;d.mkdir(exist_ok=True)
  for f in (Q/folder).glob('*.py'):shutil.copyfile(f,d/f.name)
 dest=lab/'SolverOutput';dest.mkdir(exist_ok=True)
 for part in ['pose','collision','caps']:
  name=k+'-'+part+'.gz'
  shutil.copyfile(lab/'Site/assets/lab'/name,dest/name)
 save(lab.parent/'parity.json',measure(k,'lab','Motion',lab))
 run(['Quality/check.py',k,'--workers','4'],lab,lab.parent/'analysis.log')
 with np.load(lab/'Quality/Final/Layers'/(k+'.npz'))as l,np.load(lab/'Quality/Final/Auto'/(k+'.npz'))as a:
  g=l['geometry'][:,:8,0];risk=l['visibility'][:,:8,:,0].max(axis=2)
  result=dict(frames=len(g),source=json.loads(str(l['source'])),groups=list(l['groups'][:8]),counts_by_group={},body={})
  for tag,x in [('geometry',g>0),('risk12mm',risk>=12),('risk40mm',risk>=40)]:
   result['counts_by_group'][tag]=x.sum(axis=0).tolist()
   result[tag+'_union']=int(x.any(axis=1).sum())
  result['body']={str(z):int((a['totals'][:,i,0]>0).sum()) for i,z in enumerate(a['zones'])}
  save(lab.parent/'metrics.json',result)
 return result
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('sources',type=Path,help='Folder containing cmu/113_15.bvh and cmu/13_09.bvh')
 ap.add_argument('--blender',default=shutil.which('blender'))
 a=ap.parse_args()
 f=freeze();rows=json.loads((P/'reserve.json').read_bytes())['rows']
 if W.exists():ap.error('Existing results retained. Use another clean extraction.')
 missing=[r['source']for r in rows if not (a.sources/r['source']).is_file()]
 if missing:ap.error('UNTESTED. Missing recordings: '+', '.join(missing))
 if not a.blender or not Path(a.blender).is_file():ap.error('Supply --blender with Blender 5.3 executable path')
 old=set(json.loads((P/'inventory.json').read_bytes())['inherited_bvh_sha256'].values())
 results=[]
 for item in rows:
  info=validate(a.sources/item['source'],old);old.add(info['sha256'])
  results.append(dict(**item,measured=info))
 W.mkdir(parents=True)
 save(W/'locked.json',dict(time=stamp(),source=results,frozen=f,runnerSHA256=sha(Path(__file__))))
 success=True
 for item in results:
  k=item['id'];d=W/k;d.mkdir();lab=d/'lab';raw=d/'raw'
  try:
   src=a.sources/item['source']
   if sha(src)!=item['measured']['sha256']:raise ValueError('Changed after preflight')
   run([Q/'Motion/new_take.py',src.resolve(),raw,'--id',k,'--family','cmu','--first',1,'--label',item['label'],'--credit',item['credit'],'--blender',Path(a.blender).resolve()],d,d/'generate.log')
   receipt=json.loads((raw/'receipt.json').read_bytes())
   assert receipt['sha256']==item['measured']['sha256'] and receipt['inclusive']==item['measured']['interval']
   run([Q/'WebDev/extra48.py',raw,lab],d,d/'generate.log')
   for path,h in f.items():
    if path.startswith(('Engine/','Anatomy/','Site/')) and path!='Engine/props.json':
     if sha(lab/path)!=h:raise ValueError('Unexpected copy '+path)
   # Neither held-out identifier carries an externally specified chair height.
   if k in json.loads((Q/'Engine/props.json').read_bytes()):raise ValueError('Unsupported prop metadata')
   result=inspect(lab,k)
   assert result['frames']==receipt['output_frames'] and result['source'][k+'.bin']==receipt['output_sha256']
   print(k,result['frames'],lab/'Site/lab.html')
  except Exception:
   success=False
   (d/'first-error.txt').write_text(traceback.format_exc(),'utf8')
   print('Failure preserved in',d)
 freeze()
 save(W/'finished.json',dict(time=stamp(),execution_complete=success,visual_review='required',acceptance='not_assessed'))
 if not success:raise SystemExit(1)
if __name__=='__main__':main()

