"""Offline handoff checks. Run after verify55, contacts55, eyes_check, light55 and final renders."""
from pathlib import Path
import hashlib,json,cv2,struct
import numpy as np
base=Path(__file__).resolve().parents[1]
prev=base.parent/'V55'
d=base/'Review'
def read(k,p=base):return json.loads((p/'Audit'/(k+'.json')).read_bytes())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while data:=f.read(2**20): h.update(data)
 return h.hexdigest()
a=read('verify-H2',prev);b=read('verify-F1')
assert a['checks_ok'] and b['checks_ok']
assert a['file_sha256']==sha(prev/'Blender/基石少女-V55-H2.blend')=='8867268aabcaea762bcf025073fb294721f6f6ee70a0b8ad07221a20cfb79892'
assert b['file_sha256']==sha(base/'Blender/基石少女-V55.1-F1.blend')
assert read('verify-B1',prev)['file_sha256']==sha(base.parent/'基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend')
assert set(k for k in b if a[k]!=b[k])=={'file_sha256','B1'}
assert not any(b['dependencies'].values()) and all(o['decoded'] and o['packed'] for o in b['images'].values())
u,v=a['B1'],b['B1']
added=set(v['mesh_world_f32'])-set(u['mesh_world_f32'])
changed=[k for k,q in u['mesh_world_f32'].items() if v['mesh_world_f32'][k]!=q]
assert changed==['K2 / 0538.001'] and added=={'K2 / F1.SideLocks'}
for n,hashes in u['key_geometry'].items():
 assert all(v['key_geometry'][n][key]==h for key,h in hashes.items())
 assert len(v['key_geometry'][n])==len(hashes)+(n=='0538')
assert len(u['frames'])==len(v['frames'])==172
for fr,q in u['frames'].items():
 z=v['frames'][fr]
 assert q['topology']==z['original_topology'] and q['pose']==z['pose'] and q['vertices']+2960==z['vertices']
assert u['seams']==v['seams'] and u['bones_sha256']==v['bones_sha256']
eyes=read('eyes-F1');old=read('eyes-H2')
assert old.pop('input_sha256')==a['file_sha256'] and eyes.pop('input_sha256')==b['file_sha256']
assert eyes==old
ap={k:[v[side]['aperture_mm'] for side in ('L','R')] for k,v in eyes['metrics'].items()}
assert ap['V34']==ap['candidate_F171']
contact=read('contacts-F1');s=contact['summary']
assert s['cases']==188 and s['flips']==s['collapse']==0 and all(x[2]==0 for x in s['pairs'].values())
assert s['locks_max']['between_locks']==0 and min(s['locks_min_root_links'])>0 and not read('exposed-F1')
rows=[r for r in contact['details'] if not r['blend']]
assert sorted(x['frame'] for x in rows)==list(range(172))
sleeves={k:np.sum([o['contacts'].get(k,[0]*4) for o in rows],axis=0).tolist()[:2] for k in ('0954','0974')}
assert all(z[1]==0 for z in sleeves.values())
light=read('light-F1')
assert all(not q['invalid'] for q in light.values())
assert max(np.linalg.norm(np.array(q['sun'])-np.array(q['world'])) for q in light.values())<1.e-5
assert np.allclose(light['test']['iris'],[.6,.4,-.3]) and light['controller']['sun'][0]>.78
assert read('performance-H2',prev)==read('performance-F1')
shots=read('H2-shots-100-16',prev);shots.update(read('H2-shots-100-3'))
assert shots==read('F1-shots-100-19') and len(shots)==19
for n,k in shots.items():
 for tag,p in [('F1',d),('H2',d/'Sources')]:
  with (p/(tag+'-'+n+'.png')).open('rb') as f:header=f.read(24)
  assert list(struct.unpack('>II',header[16:24]))==k[:2]
print('Geometry, rigs, contacts, expressions, lighting and matched shots pass.',sleeves,flush=True)
page=d/'基石少女-V55.1-看图.html';src=page.read_text('utf8')
videos={}
for name,w,h,count in [('动态对照',1400,928,96),('挥手与笑眼',900,1200,144)]:
 movie=d/('基石少女-V55.1-'+name+'.mp4')
 assert movie.name in src
 cap=cv2.VideoCapture(str(movie));assert cap.get(5)==24 and (cap.get(3),cap.get(4))==(w,h)
 frames=0;last=None;diffs=[]
 while True:
  ok,fr=cap.read()
  if not ok:break
  f=fr[::6,::6];assert f.std()>10
  if last is not None:diffs.append(float(cv2.absdiff(f,last).mean()))
  last=f.copy();frames+=1
 cap.release()
 assert frames==count and max(diffs)>1 and np.median(diffs)>.01
 videos[name]=dict(width=w,height=h,fps=24,decoded=frames,max_diff=max(diffs),median_diff=np.median(diffs))
assert len(read('turn-F1-100'))==144
files={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()}
report=dict(scope='Blender B1 and Cycles. Motion and secondary hair contact checks limited to sample set.',source=a['file_sha256'],candidate=b['file_sha256'],packed_images=len(b['images']),preserved_actions=b['actions'],seam_max_mm=v['seams']['max_mm'],changed_original=changed,added=list(added),aperture_mm=ap,unchanged_face_eyelash_shapes=True,original_pose_frames=len(rows),sleeve_pairs_in_172_base_frames=sleeves,all_188_cases=s,matched_shots=len(shots),videos=videos,review_sha256=files)
(base/'Audit/accept-F1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('PASS',videos)
