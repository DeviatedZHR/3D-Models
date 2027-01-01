"""Read-only comparison of studio exports, original action, BVH provenance and motion checks."""
from pathlib import Path
import json,hashlib,sys,cv2,numpy as np
base=Path(__file__).resolve().parents[1];root=base.parent;prev=root/'V55.3';d=base/'Review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def report(n,p=base):return json.loads((p/'Audit'/(n+'.json')).read_bytes())
def im(p):return cv2.imdecode(np.fromfile(str(p),np.uint8),1)
old=report('verify-L1',prev);new=report('verify-M1')
assert old['checks_ok'] and new['checks_ok']
assert old['file_sha256']==sha(prev/'Blender/基石少女-V55.3-L1.blend')=='8a1fc75bec0686391b36b19c415fd8a6dc62d4c72d62d02b809ef788c17ed49d'
assert new['file_sha256']==sha(base/'Blender/基石少女-V55.4-M1.blend')
assert sha(root/'基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend')=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
assert all(v==new[k] for k,v in old.items() if k!='file_sha256')
assert new['all_actions']['count']==80 and new['new_motions']['count']==8
assert not any(new['dependencies'].values()) and len(new['images'])==26
eyes=report('eyes-M1');oldEyes=report('eyes-L1',prev)
assert eyes.pop('input_sha256')==new['file_sha256'] and oldEyes.pop('input_sha256')==old['file_sha256'] and eyes==oldEyes
assert all(eyes['metrics']['V34'][n]['aperture_mm']==eyes['metrics']['candidate_F171'][n]['aperture_mm'] for n in ['L','R'])
for v in report('sources')['sources'].values():assert sha(root/'V49/Motion/sources/bandai'/v['filename'])==v['sha']
track=report('M1-dynamics');r=track[-175:]
assert [v['frame'] for v in r]==list(range(180,355))
assert all(v['file']==new['file_sha256'] and v['drivers_valid'] for v in r)
delta=max(x for v in r for x in v['sole_delta_mm'].values())
assert delta<.001
assert max(v['seam'] for v in r)<.001 and all(v['self'+k]==0 for v in r for k in ('0938','0939','0941','0942'))
pairs={k:max(v['pairs'][k] for v in r) for k in r[0]['pairs']}
assert {k for k,v in pairs.items() if v}=={'0939/0940','0939/0943'}
for v in r:
 assert v['expression']['Blink']<=1 and v['expression']['Blink']>=0
assert r[0]['expression']==r[-1]['expression'] and r[115]['expression']['Blink']==1
angle={n:[min(v[n] for v in r[20:60]),max(v[n] for v in r[20:60])] for n in ('elbow','upper','palm','wrist')}
assert 82<angle['elbow'][0]<=angle['elbow'][1]<97 and angle['palm'][1]<20
seed=report('L1-stills');current=report('M1-stills')
assert all(current[n]==v for n,v in seed.items()) and len(current)==13
for n,vals in current.items():
 frame=im(d/('M1-'+n+'.png'))
 assert frame.shape[:2]==(vals[5],vals[4]) and frame.std()>15
for n in ('全身对照','挥手对照'):assert im(d/('基石少女-V55.4-'+n+'.jpg')).std()>15
print('PASS: original 172 frames, 80 original actions, all meshes and eyes, 175 new frames. Sole delta (mm)',delta,angle,flush=True)
def video(name,N,w,h):
 f=d/('基石少女-V55.4-'+name+'.mp4');cap=cv2.VideoCapture(str(f));assert cap.isOpened()
 assert int(cap.get(5))==24 and int(cap.get(3))==w and int(cap.get(4))==h
 last=None;diffs=[];i=0;quality=[]
 while True:
  ok,frame=cap.read()
  if not ok:break
  assert frame.std()>15
  comp=frame[::5,::5]
  if last is not None:diffs.append(float(cv2.absdiff(comp,last).mean()))
  last=comp.copy()
  sample=(base/'Temp/film'/('M1-%03d.png'%i)) if N==175 else base/'Temp/compare-proof.png'
  if ((N==175 and i%10==0) or (N==86 and i==29)) and sample.exists():
   q=im(sample);quality.append(float(cv2.absdiff(q,frame).mean()))
  i+=1
 cap.release()
 assert i==N and np.median(diffs)>.1
 if quality:assert max(quality)<5
 print(name,i,'frames',np.round([min(diffs),np.median(diffs),max(diffs)],2),'samples',len(quality),flush=True)
 return dict(frames=N,size=[w,h],fps=24,sha256=sha(f),maximum_reference_error=max(quality) if quality else None)
ab=video('挥手动态对照',86,1124,736)
if '--still' in sys.argv:sys.exit()
main=video('挥手与欠身',175,900,1200)
camera=report('camera-100')
assert len(camera)==175 and all(q[1]==v['frame'] for q,v in zip(camera,r))
out=dict(file=new['file_sha256'],baseline=old['file_sha256'],source=report('sources'),unchanged_meshes=new['mesh_comparison'],original_actions=new['all_actions'],added_actions=new['new_motions'],baseline_frames=172,performance_frames=len(r),wave_200_239_degrees=angle,sole_delta_mm=delta,max_seam_mm=max(v['seam'] for v in r),tested_pairs_peak=pairs,main=main,comparison=ab,review={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()})
(base/'Audit/accept-M1.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
