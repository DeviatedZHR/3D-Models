"""Read-only decode and numerical comparison. No image processing for the released video."""
import cv2, hashlib, numpy as np, json, sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
a=base/'Audit';d=base/'Temp/final';old=base.parent/'V59'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(k):return json.loads((a/(k+'.json')).read_bytes())
def save(k,v):(a/(k+'.json')).write_text(json.dumps(v,indent=1,allow_nan=False,ensure_ascii=False),'utf8')
def read(f):return cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_COLOR)
def mae(a,b):return float(cv2.absdiff(a,b).mean())
def flatten(cam):return np.r_[cam[0],cam[1],cam[2]]
cv2.setNumThreads(2)
model=base/'Blender/基石少女-V60-V2.blend'
h=sha(model)
m=get('build-V2')
assert m['sha256']==h and m['source']==sha(old/'Blender/基石少女-V59-U1.blend')
prev=json.loads((old/'Audit/build-U1.json').read_bytes())
assert all(m[k]==prev[k] for k in ('notes','cameras','camera_anchor_sha','files','pel','root','chest','yaw'))
for k,v in m['tools'].items():assert hashlib.sha256((base/'Tools'/(k+'.py')).read_text('utf8').encode()).hexdigest()==v
summary=dict(sha256=h,U1=m['source'],frames=528,range=[4350,4877],views=['full','face'],fps=24)
sc=get('scan-V2')
assert sc==json.loads((old/'Audit/scan-U1.json').read_bytes()) and list(map(int,sc))==list(range(4350,4878))
if 'decode' not in sys.argv:
 q=get('check-V2');i=get('identity60-V2');r=get('ribcheck-V2');b=get('ribbase');c=get('dynamics-V2');fr=get('framing')
 assert q['sha256']==r['source']==c['source']==fr['source']==i['files_sha256']['V2']==h
 assert i['checks_ok'] and i['eyes']['max_stat_delta_vs_U1_mm']==0
 assert q['n']==r['count']==c['frames']==len(sc)==528 and q['step']==1
 assert not r['hits'] and not r['in_memory'] and r['n']==0
 assert not any(q['summary'][key] for key in ('hits','inner','seam'))
 assert max(q['summary']['pin_max_mm'].values())<.001
 assert not c['rear_arc_hits'] and not c['contact_count_changes']
 assert all(r['ribbon_mount_max_mm']<.001 for k,r in c['displacements'].items() if k in ('0948','0949','0950'))
 assert sum(map(len,c['edging'].values()))==40
 assert min(fr['minimum']['face']['pixels'][:3]+fr['minimum']['full']['pixels'])>0
 summary.update(protected=i['checks'],camera_and_expression_match=True,framing=fr['minimum'],standard_pairs=len(q['pairs']),anchors=sum(map(len,q['pin_map'].values())),ribbon_pairs=len(r['pairs']),U1_ribbon_0949_0953_hits=sum('0949/0953'in v for v in b.values()),V2_ribbon_hits=r['n'],V2_rear_arc_hits=len(c['rear_arc_hits']),wing_pair_changes=len(c['contact_count_changes']),wing_comparisons=c['wing_pairs'],displacement_mm=c['displacements'])
 save('motion-check',summary)
 print('Motion checks OK',summary['U1_ribbon_0949_0953_hits'],summary['V2_ribbon_hits'],flush=True)
 if 'motion' in sys.argv:sys.exit(0)
else:summary=get('motion-check')
assert summary['sha256']==h
index={};media={}
for k in ('full','face','pair','compare'):
 record=get('film-'+k)
 f=base/'Review'/record['file']
 assert record['source']==h and sha(f)==record['sha256']
 c=cv2.VideoCapture(str(f));assert c.isOpened() and abs(c.get(cv2.CAP_PROP_FPS)-24)<1e-5
 if k=='pair':assert all(record['shots'][v]==get('film-'+v)['shots'][v] for v in ('full','face'))
 err=[];motion=[];prev=None
 for idx in range(528):
  ok,p=c.read()
  assert ok and p.shape==(960,1440 if k in ('pair','compare')else 720,3)
  viewerr=[]
  if k!='compare':
   for j,(v,entries) in enumerate(record['shots'].items()):
    z=entries[idx];path=d/z['file']
    assert z['f']==4350+idx and z['sha256']==sha(path)
    if k!='pair':
     info=json.loads(path.with_suffix('.json').read_bytes())
     assert info['frame']==z['f'] and info['sha']==z['sha256'] and info['source']==h
     assert info['quality']==80 and info['samples']==5 and info['device']=='GPU'
     assert np.max(np.abs(flatten(sc[str(z['f'])]['cams'][v])-flatten(info['camera'])))<1e-4
     index[path.stem]=info
    viewerr.append(mae(p[:,720*j:720*(j+1)],read(path)))
  else:
   fsrc,v,ha,hb=record['rows'][idx];assert fsrc==4350+idx
   for j,code in enumerate(('U1','V2')):
    folder=base/'Temp'/('detail'+code) if v=='insert' else d if j else old/'Temp/frames'
    path=folder/(v+str(fsrc)+'.png')
    assert sha(path)==(hb if j else ha)
    viewerr.append(mae(p[92:,720*j:720*(j+1)],read(path)[92:]))
  err.append(max(viewerr))
  if prev is not None:motion.append(mae(prev,p))
  prev=p
 assert not c.read()[0];c.release()
 media[k]=dict(file=f.name,sha256=record['sha256'],decoded_frames=len(err),mae_mean=sum(err)/len(err),mae_max=max(err),min_motion=min(motion),peak_motion=max(motion),peak_between=int(np.argmax(motion)))
 print(k,media[k],flush=True)
 assert max(err)<5. and min(motion)>.001
summary['films']=media
summary['scripts']={p.name:sha(p) for p in (base/'Tools').glob('*.py')}
assert len(index)==1056
save('frame-index',index);save('release',summary)
