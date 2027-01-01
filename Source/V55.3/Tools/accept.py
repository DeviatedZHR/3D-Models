"""Recheck L1 after Blender audits and rendering."""
from pathlib import Path
import sys,json,hashlib,struct,cv2
import numpy as np
base=Path(__file__).resolve().parents[1]
f1=base.parent/'V55.1';prev=base.parent/'V55.2';d=base/'Review'
def read(k,p=base):return json.loads((p/'Audit'/(k+'.json')).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=read('verify-F1',f1);b=read('verify-L1')
assert a['checks_ok'] and b['checks_ok']
assert a['file_sha256']==sha(f1/'Blender/基石少女-V55.1-F1.blend')=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
assert b['file_sha256']==sha(base/'Blender/基石少女-V55.3-L1.blend')
assert sha(base.parent/'基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend')=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
assert sha(prev/'Blender/基石少女-V55.2-R1.blend')==read('verify-R1',prev)['file_sha256']
assert {k for k in a if a[k]!=b[k]}=={'file_sha256'}
assert not any(b['dependencies'].values()) and all(o['packed'] and o['decoded'] for o in b['images'].values())
assert b['mesh_comparison']['changed']==[] and b['B1']==a['B1'] and b['A1']==a['A1']
assert len(b['B1']['frames'])==172 and b['actions']==a['actions'] and b['actions']['count']==79
assert b['extra_action']['slots']==['0010','0012','0422','0423'] and b['extra_action']['curves']==22
assert b['all_actions']['count']==80
play=read('check-expression-L1')
assert play['source']==b['file_sha256'] and play['manual_edit_guard'] and play['toggled_off_at_57']
assert play['n_frames']==125 and max(play['seam_max_mm'])<.001
eyes=read('eyes-L1');old=read('eyes-F1',f1)
assert old.pop('input_sha256')==a['file_sha256'] and eyes.pop('input_sha256')==b['file_sha256'] and eyes==old
ap={k:[v[side]['aperture_mm'] for side in ('L','R')] for k,v in eyes['metrics'].items()}
assert ap['V34']==ap['candidate_F171']
light=read('light-L1')
assert all(not q['invalid'] and np.allclose(q['actual_rim'],q['linked_rim'],atol=1.e-5) for q in light.values())
assert light['rim_off']['energy']==0. and light['rim_max']['energy']==1.
assert np.allclose(light['test']['iris'],[.6,.4,-.3]) and light['controller']['sun'][0]>.78
shots=read('F1-shots-100-19',f1);shots.update(read('F1-shots-100-5',prev))
assert shots==read('R1-shots-100-24',prev)==read('L1-shots-100-24') and len(shots)==24
for n,k in shots.items():
 for tag,p in [('L1',d),('F1',d/'Sources'),('R1',d/'Sources')]:
  path=p/(tag+'-'+n+'.png')
  with path.open('rb') as f:header=f.read(24)
  assert list(struct.unpack('>II',header[16:24]))==k[:2]
  if tag!='L1':assert sha(path)==sha(prev/('Review' if tag=='R1' else 'Review/Sources')/path.name)
  else:assert cv2.imdecode(np.fromfile(str(path),np.uint8),1).std()>15
assert len(list(d.glob('*.jpg')))==2
for path in d.glob('*.jpg'):assert cv2.imdecode(np.fromfile(str(path),np.uint8),1).std()>15
for path in (d/'Sources').glob('*.png'):
 if not path.name.startswith(('F1','R1')):assert sha(path)==sha(prev/'Review/Sources'/path.name)
print('Verified F1 mesh, actions, pose frames, V34 eyes, expression, studio lights and 24 cameras',flush=True)
if '--stills' in sys.argv:sys.exit()
movie=d/'基石少女-V55.3-回眸浅笑.mp4'
cap=cv2.VideoCapture(str(movie));assert cap.get(5)==24 and (cap.get(3),cap.get(4))==(900,1120)
frames=0;last=None;diffs=[]
while True:
 ok,fr=cap.read()
 if not ok:break
 f=fr[::6,::6];assert f.std()>10
 if last is not None:diffs.append(float(cv2.absdiff(f,last).mean()))
 last=f.copy();frames+=1
cap.release()
assert frames==124 and max(diffs)>1 and np.median(diffs)>.01
motion=read('motion-L1-100'); track=read('expression-L1')
assert len(motion)==frames and len(track)==125
for i,cue in enumerate(motion):
 assert cue['i']==i and cue['body']==max(68,min(i,114))
 assert all(cue[k]==v for k,v in track[i]['0010'].items())
assert all(motion[i]['Blink']==1 for i in [19,*range(53,61),96])
movie_data=dict(width=900,height=1120,fps=24,decoded=frames,max_diff=max(diffs),median_diff=np.median(diffs))
files={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()}
report=dict(scope='B1 Cycles studio and supplied motion only',source=a['file_sha256'],candidate=b['file_sha256'],packed_images=len(b['images']),preserved_actions=b['actions'],new_action=b['extra_action'],expression=play,seam_max_mm=b['B1']['seams']['max_mm'],mesh=b['mesh_comparison'],aperture_mm=ap,original_pose_frames=len(b['B1']['frames']),matched_shots=len(shots),film=movie_data,review_sha256=files)
(base/'Audit/accept-L1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('PASS',movie_data)
