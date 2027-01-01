"""Compare saved projects, contact evidence, cameras and delivered pixels / film. No Blender required."""
from pathlib import Path
import sys,json,hashlib,struct,cv2
import numpy as np
base=Path(__file__).resolve().parents[1]
prev=base.parent/'V55.1';d=base/'Review'
def read(k,p=base):return json.loads((p/'Audit'/(k+'.json')).read_bytes())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while data:=f.read(2**20):h.update(data)
 return h.hexdigest()
a=read('verify-F1',prev);b=read('verify-R1')
assert a['checks_ok'] and b['checks_ok']
assert a['file_sha256']==sha(prev/'Blender/基石少女-V55.1-F1.blend')=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
assert b['file_sha256']==sha(base/'Blender/基石少女-V55.2-R1.blend')
assert sha(base.parent/'基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend')=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
assert set(k for k in b if a[k]!=b[k])=={'file_sha256','B1'}
assert not any(b['dependencies'].values()) and all(o['decoded'] and o['packed'] for o in b['images'].values())
u,v=a['B1'],b['B1']
added=set(v['mesh_world_f32'])-set(u['mesh_world_f32'])
changed=[k for k,q in u['mesh_world_f32'].items() if v['mesh_world_f32'][k]!=q]
assert changed==['K2 / 0538.001'] and added=={'K2 / R1.Sweeps'}
for n,hashes in u['key_geometry'].items():
 assert all(v['key_geometry'][n][key]==h for key,h in hashes.items())
 assert len(v['key_geometry'][n])==len(hashes)+(n=='0538')
assert len(u['frames'])==len(v['frames'])==172
for fr,q in u['frames'].items():
 z=v['frames'][fr]
 assert q['topology']==z['f1_topology'] and q['pose']==z['pose'] and q['vertices']+2624==z['vertices']
assert u['seams']==v['seams'] and u['bones_sha256']==v['bones_sha256']
eyes=read('eyes-R1');old=read('eyes-F1',prev)
assert old.pop('input_sha256')==a['file_sha256'] and eyes.pop('input_sha256')==b['file_sha256']
assert eyes==old
ap={k:[v[side]['aperture_mm'] for side in ('L','R')] for k,v in eyes['metrics'].items()}
assert ap['V34']==ap['candidate_F171']
contact=read('contacts-R1');s=contact['summary']
assert s['cases']==188 and s['flips']==s['collapse']==0 and all(x[2]==0 for x in s['pairs'].values())
assert s['lock_main_pairs'][2:]==[0,0] and s['locks_max']['between_locks']==0 and not read('exposed-R1')
rows=[r for r in contact['details'] if not r['blend']]
assert sorted(x['frame'] for x in rows)==list(range(172))
e=read('swept-R1')['summary']
assert e['cases']==188 and e['other_meshes']==130 and e['strands']==4
assert not any(e[k] for k in ('external_pairs','self_pairs','between_strands','degenerate','below_5_um2'))
assert all(p['main_min_pairs']>0 and p['main_max_ring']<=12 and p['main_split_cases']==0 for p in e['profiles'])
light=read('light-R1')
assert all(not q['invalid'] for q in light.values())
assert all(np.allclose(q['actual_rim'],q['linked_rim'],atol=1.e-5) for q in light.values())
assert light['rim_off']['energy']==0. and light['rim_max']['energy']==1.
assert np.allclose(light['test']['iris'],[.6,.4,-.3]) and light['controller']['sun'][0]>.78
shots=read('F1-shots-100-19',prev);shots.update(read('F1-shots-100-5'))
assert shots==read('R1-shots-100-24') and len(shots)==24
for n,k in shots.items():
 for tag,p in [('R1',d),('F1',d/'Sources')]:
  path=p/(tag+'-'+n+'.png')
  with path.open('rb') as f:header=f.read(24)
  assert list(struct.unpack('>II',header[16:24]))==k[:2]
  if tag=='F1' and (prev/'Review'/path.name).exists():assert sha(path)==sha(prev/'Review'/path.name)
for path in d.glob('*.jpg'):
 assert cv2.imdecode(np.fromfile(str(path),np.uint8),1).std()>15
print('F1 and R1 independently checked against the stored Blender reports, 24 matched views, 188 pose cases, 4 locks.',flush=True)
if '--stills' in sys.argv:sys.exit()
movie=d/'基石少女-V55.2-银发环绕.mp4'
cap=cv2.VideoCapture(str(movie));assert cap.get(5)==24 and (cap.get(3),cap.get(4))==(800,960)
frames=0;last=None;diffs=[]
while True:
 ok,fr=cap.read()
 if not ok:break
 f=fr[::6,::6];assert f.std()>10
 if last is not None:diffs.append(float(cv2.absdiff(f,last).mean()))
 else:first=f.copy()
 last=f.copy();frames+=1
cap.release()
assert frames==168 and max(diffs)>1 and np.median(diffs)>.01
assert len(read('orbit'))==168
movie_data=dict(width=800,height=960,fps=24,decoded=frames,max_diff=max(diffs),median_diff=np.median(diffs),loop_diff=float(cv2.absdiff(last,first).mean()))
files={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()}
report=dict(scope='Blender B1 and Cycles. Sampled poses only. Main-hair root insertion intentional. No game export.',source=a['file_sha256'],candidate=b['file_sha256'],packed_images=len(b['images']),preserved_actions=b['actions'],seam_max_mm=v['seams']['max_mm'],changed_original=changed,added=list(added),aperture_mm=ap,unchanged_face_eyelash_shapes=True,original_pose_frames=len(rows),original_hair_188=s,added_hair_188=e,matched_shots=len(shots),film=movie_data,review_sha256=files)
(base/'Audit/accept-R1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('PASS',movie_data)
