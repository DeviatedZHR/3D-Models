"""Check all frames in the released motion, both camera paths and decoded exports. No asset changes."""
from pathlib import Path
import numpy as np, sys, json, hashlib
base=Path(__file__).resolve().parents[1]
a=base/'Audit'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  for b in iter(lambda:r.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def get(key):return json.loads((a/(key+'.json')).read_bytes())
def save(k,v):(a/(k+'.json')).write_text(json.dumps(v,indent=1,allow_nan=False,ensure_ascii=False),'utf8')
h=sha(base/'Blender/基石少女-V59-U1.blend')
t1=sha(base.parent/'V58/Blender/基石少女-V58-T1.blend')
main=get('build-U1')
identity=get('identity59-U1')
assert identity['checks_ok'] and identity['files_sha256']['U1']==main['sha256']==h
assert main['source']==identity['files_sha256']['T1']==t1
assert len(main['mapped'])==6 and len(set(main['mapped'].values()))==2
assert len(identity['legacy_world_frames'])==140
assert main['camera_anchor_sha']==sha(a/main['camera_anchor'])
assert all(v==sha(base/f'Tools/{k}.npz')for k,v in main['files'].items())
frames=list(range(4350,4878))
out=dict(blend=h,source=t1,fps=24,seconds=22,frames=len(frames),identity=identity['checks'],legacy=len(identity['legacy_world_frames']),
 geometry={},capture_hashes=main['files'],remapped_coordinates=main['mapped'])
for k,source in [('U1',main),('alt',get('build-Dx'))]:
 j=get('check-'+k);s=j['summary'];r=j['frames']
 assert j['fps']==24 and j['sha256']==source['sha256']
 assert source['source']==t1 and source['files']==main['files'] and source['sim'][0]['n']==528
 assert [v['f']for v in r]==frames and len(set(j['pairs']))==307
 assert sum(map(len,j['pin_map'].values()))==165
 assert not s['airborne'] and not any(s[i]['under_floor_gt_1mm'] for i in 'LR')
 assert not any(x.get(p) for x in r for p in ['hits','seam','inner','hand_head'])
 assert max(s['pin_max_mm'].values())<.001
 g=out['geometry'][k]=dict(n=len(r),clock=source['events'],cuts=j['cuts'],pairs=307,extra_hand_head=10,contact_frames=0,anchors=165,peak_gap_mm=max(s['pin_max_mm'].values()),
  peak_median_slide_mm=max(max(v.get(c,{}).get('slide',0)for c in 'LR') for v in r),unsupported_frames=s['airborne'],peak_rotation=s['peak_rot'],peak_speed=s['peak_speed'],peak_change=s['peak_dv'])
 assert g['cuts']==[4350]
scan=get('scan-U1')
assert list(map(int,scan))==frames
actual=[v['keys'] for v in scan.values()]
for row,k in zip(main['notes'],actual):
 assert abs(row['eyes'][0]-(k['LookRight']-k['LookLeft']))<.0001
 assert abs(row['eyes'][1]-(k['LookUp']-k['LookDown']))<.0001
 assert abs(row['blink']-k['Blink'])<.0001 and abs(row['smile']-k['Smile'])<.0001
 assert 0<=k['Blink']<=1. and 0<=k['HappyLid']<=k['Blink']
 if k['Blink']>.98:assert max(k['LookLeft'],k['LookRight'],k['LookUp'],k['LookDown'])<.002
out['mask_max_error_mm']=max(v['mask_error_mm']for v in scan.values())
assert out['mask_max_error_mm']<.002
out['face']={k:[min(v[k]for v in actual),max(v[k] for v in actual)]for k in actual[0]}
b=[k['Blink']>.85 for k in actual]
out['closures']=[i for i,v in enumerate(b) if v and not b[i-1]]
assert len(out['closures'])>=6
evt=main['events']['notice']
def first_event(seq,threshold):return next(i for i in range(evt,evt+25) if abs(seq[i]-seq[evt])>threshold)
eye=first_event([x['LookRight']-x['LookLeft'] for x in actual],.1)
head=first_event([x['face'][0] for x in scan.values()],1.)
out['notice']={'eye_f':eye+4350,'head_f':head+4350,'lead_s':(head-eye)/24}
assert 0<head-eye<14
out['path_length_m']=float(np.linalg.norm(np.diff(np.array(main['root'])[:,:2],axis=0),axis=1).sum())
out['yaw_change_deg']=float(np.rad2deg(main['yaw'][-1]-main['yaw'][0]))
out['cameras']={k:{'min_lens':min(v['cams'][k][2] for v in scan.values()),'max_lens':max(v['cams'][k][2] for v in scan.values())}for k in ['full','face']}
print('Check',out['notice'],out['closures'],out['path_length_m'],out['mask_max_error_mm'],flush=True)
save('verification',out)
if '--model' in sys.argv:sys.exit()
import cv2
def read(f):return cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_COLOR)
def mae(a,b):return float(cv2.absdiff(a,b).mean())
cv2.setNumThreads(2)
dir=base/'Temp/frames'
out['render_parity']={}
for name in ('face','full'):
 v={}
 for f in sorted((base/'Temp/parity').glob(name+'*.png')):
  k=4350+int(f.stem[4:])
  q=dir/(name+str(k)+'.png')
  v[k]=mae(read(q),read(f))
 assert len(v)==10 and max(v.values())<.45,v
 out['render_parity'][name]=v
coverage=get('framing')
assert coverage['source']==h and list(map(int,coverage['frames']))==frames
assert min(min(c['pixels'])for c in coverage['minimum'].values())>0.
out['margins_px']=coverage['minimum']
media={}
for k in ('full','face','pair'):
 record=get('film-'+k)
 f=base/'Review'/record['file']
 assert record['source']==h and sha(f)==record['sha256']
 c=cv2.VideoCapture(str(f));assert c.isOpened() and abs(c.get(cv2.CAP_PROP_FPS)-24)<1e-5
 if k=='pair':assert all(record['shots'][v]==get('film-'+v)['shots'][v] for v in ('full','face'))
 err=[];motion=[];prev=None
 for idx in range(528):
  ok,p=c.read()
  assert ok and p.shape==(960,1440 if k=='pair'else 720,3)
  viewerr=[]
  for j,(v,entries) in enumerate(record['shots'].items()):
   z=entries[idx];path=dir/z['file']
   assert z['f']==4350+idx and z['sha256']==sha(path)
   viewerr.append(mae(p[:,720*j:720*(j+1)],read(path)))
  err.append(max(viewerr))
  if prev is not None:motion.append(mae(prev,p))
  prev=p
 assert not c.read()[0];c.release()
 assert max(err)<5. and min(motion)>.001
 media[k]=dict(file=f.name,sha256=record['sha256'],decoded_frames=len(err),mae_mean=sum(err)/len(err),mae_max=max(err),min_motion=min(motion),peak_motion=max(motion),peak_between=int(np.argmax(motion)))
 print(k,media[k],flush=True)
out['films']=media
out['scripts']={p.name:sha(p) for p in (base/'Tools').glob('*.py')}
save('release',out)
