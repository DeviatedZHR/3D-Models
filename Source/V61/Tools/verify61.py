"""Read back and validate actual rendered, encoded, and delivered assets."""
import cv2, hashlib, numpy as np, json, sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
a=base/'Audit';d=base/'Temp/final';old=base.parent/'V60'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(k):return json.loads((a/(k+'.json')).read_bytes())
def save(k,v):(a/(k+'.json')).write_text(json.dumps(v,indent=1,allow_nan=False,ensure_ascii=False),'utf8')
def read(f):return cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_COLOR)
def mae(a,b):return float(cv2.absdiff(a,b).mean())
def flatten(cam):return np.r_[cam[0],cam[1],cam[2]]
cv2.setNumThreads(2)
tag='W3'
model=base/('Blender/基石少女-V61-'+tag+'.blend')
h=sha(model);m=get('build-'+tag);raw=get('build-W1')['sha256']
eq=get('match-'+tag);orig=get('match-W1')
assert orig['frames']==eq['frames'] and orig['source']==raw and eq['source']==h and len(eq['frames'])==336
assert h==m['sha256'] and m['source']==sha(old/'Blender/基石少女-V60-V2.blend')
for k,v in m['tools'].items():assert hashlib.sha256((base/'Tools'/(k+'.py')).read_text('utf8').encode()).hexdigest()==v,k
assert sha(base/'Tools/moveguide.bvh')==get('moveguide')['sha256']
q=get('check-'+tag);b=get('ribcheck-'+tag);test=get('manual-'+tag);id61=get('identity-'+tag)
assert id61['files_sha256'][tag]==h
assert test['source']==q['sha256']==b['source']==h
assert id61['checks_ok'] and q['n']==b['count']==336
assert not any(q['summary'][key] for key in ['hits','inner','seam','airborne']) and not b['n']
assert max(q['summary']['pin_max_mm'].values())<.01
assert test['rebuild_equal'] and test['reject_overlap'] and all(not test[k]['hits'] for k in ['crouch','arms','turn'])
sc=id61['new_performance']['rows'];assert len(sc)==336
summary=dict(sha256=h,V2=m['source'],frames=336,range=[4900,5235],views=['full','face'],fps=24,checks=id61['checks'],clothing=q['summary'],ribbon_and_belt=b['n'],extra_frames=sum(test[k]['n']for k in ('arms','crouch','turn')))
for v,rows in m['paths'].items():
 for j,cam in enumerate(rows):
  got=sc[str(j+4900)]['camera'][v]
  assert np.max(abs(flatten(cam)-flatten(got)))<1e-4
t='D'+tag
extra=get('build-'+t);framing=get('framing-'+t);q2=get('check-'+t);b2=get('ribcheck-'+t)
assert extra['source']==h and sha(base/('Temp/基石少女-V61-'+t+'.blend'))==extra['sha256']==q2['sha256']==b2['source']==framing['source']
assert len(framing['shots'])==q2['n']==b2['count']==252
assert not any(q2['summary'][key] for key in ['hits','inner','seam','airborne']) and not b2['n']
assert max(q2['summary']['pin_max_mm'].values())<.01
summary['secondary_test']=dict(cuts=extra['samples'],sha256=extra['sha256'],clothing=q2['summary'],ribbon_and_belt=b2['n'])
summary['render_match']=dict(original=raw,release=h,render_mesh_count=eq['n'],identical_evaluated_frames=len(eq['frames']))
combined=get('build-W3-完整版');combined_file=base/'Blender/基石少女-V61-W3-完整版.blend'
whole=sha(combined_file);proof=get('identity-W3-完整版')
assert whole==combined['sha256']==proof['files_sha256']['W3-完整版'] and proof['checks_ok']
assert combined['branch']==h and combined['extra']==extra
for key,reference,count in [('',eq,336),('-extra',get('match-DW3-extra'),252)]:
 z=get('match-W3-完整版'+key)
 assert whole==z['source'] and z['frames']==reference['frames'] and len(z['frames'])==count
assert get('match-DW3-extra')['source']==extra['sha256']
replay=get('replay')
assert replay['source']==whole and all(item['unchanged'] and item['n']==11 for item in replay['rebuild'].values()) and replay['refused_multi_clip']
summary['delivery']=dict(file=combined_file.name,sha256=whole,frames=588,identical=True,recalculated=replay['rebuild'],checks=proof['checks'])
heel=get('contact')
assert heel['source']==whole
summary['heel_test']=heel['contacts']
print('motion ok',summary['extra_frames'],flush=True)
if 'motion' in sys.argv:sys.exit(0)
index={};media={}
for k in ('full','face','pair',t):
 more=k==t
 active=extra['sha256'] if more else raw
 start=5400 if more else 4900
 frames=framing['shots'] if more else sc
 if more and 'await' in sys.argv:
  import time
  t0=time.monotonic()
  while not (a/('film-'+k+'.json')).exists():
   assert time.monotonic()-t0<240
   time.sleep(2.)
  time.sleep(1.)
 record=get('film-'+k)
 f=base/'Review'/record['file']
 assert record['source']==active and sha(f)==record['sha256']
 c=cv2.VideoCapture(str(f));assert c.isOpened() and abs(c.get(cv2.CAP_PROP_FPS)-24)<1e-5
 if k=='pair':assert all(record['shots'][v]==get('film-'+v)['shots'][v] for v in ('full','face'))
 err=[];motion=[];prev=None
 for idx in range(252 if more else 336):
  ok,p=c.read()
  assert ok and p.shape==(960,1440 if k=='pair' else 840 if more else 720,3)
  viewerr=[]
  for j,(v,entries) in enumerate(record['shots'].items()):
   z=entries[idx];path=(base/'Temp'/t if more else d)/z['file']
   assert z['f']==start+idx and z['sha256']==sha(path)
   if k!='pair':
    info=json.loads(path.with_suffix('.json').read_bytes())
    assert info['frame']==z['f'] and info['sha']==z['sha256'] and info['source']==active
    assert info['quality']==80 and info['samples']>=6 and info['device']=='GPU'
    assert np.max(np.abs(flatten(frames[str(z['f'])]['camera'] if more else frames[str(z['f'])]['camera'][v])-flatten(info['camera'])))<1e-4
    index[path.stem]=info
   viewerr.append(mae(p if more else p[:,720*j:720*(j+1)],read(path)))
  err.append(max(viewerr))
  if prev is not None:motion.append(mae(prev,p))
  prev=p
 assert not c.read()[0];c.release()
 media[k]=dict(file=f.name,sha256=record['sha256'],decoded_frames=len(err),mae_mean=sum(err)/len(err),mae_max=max(err),min_motion=min(motion),peak_motion=max(motion),peak_between=int(np.argmax(motion)))
 print(k,media[k],flush=True)
 assert max(err)<5. and min(motion)>.001
summary['films']=media
summary['scripts']={p.name:sha(p) for p in (base/'Tools').glob('*.py')}
assert len(index)==924
save('frame-index',index);save('release',summary)
