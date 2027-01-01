from pathlib import Path
import hashlib,json,cv2,base64,struct,re
import numpy as np
base=Path(__file__).resolve().parents[1]
a=base/'Audit';d=base/'Review'
def read(k):return json.loads((a/(k+'.json')).read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
b,c,h=[read('verify-'+t) for t in ['B1','C1','H2']]
for tag,k in [('C1',c),('H2',h)]:
 assert k['checks_ok'] and k['file_sha256']==sha(base/'Blender'/('基石少女-V55-'+tag+'.blend'))
assert b['file_sha256']==sha(base.parent/'基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend')
assert all(b[k]==c[k] for k in b if k!='file_sha256')
assert [k for k in b if h[k]!=b[k]]==['file_sha256','B1']
u,v=b['B1'],h['B1']
changed=[k for k,q in v['mesh_world_f32'].items() if u['mesh_world_f32'][k]!=q]
assert changed==['K2 / 0538.001']
for n,hashes in u['key_geometry'].items():
 assert all(v['key_geometry'][n][key]==h0 for key,h0 in hashes.items())
assert sum(len(v['key_geometry'][n])-len(x) for n,x in u['key_geometry'].items())==1
assert all(v['frames'][fr][key]==x[key] for fr,x in u['frames'].items() for key in ('topology','pose','vertices'))
assert u['seams']==v['seams']
for key in ['source_topology','armatures','bones_sha256']:assert u[key]==v[key]
contact=read('contacts-H2')
s=contact['summary']
assert s['cases']==188 and s['flips']==s['collapse']==0 and all(x[2]==0 for x in s['pairs'].values())
ranges=[min(r['length_range'][0] for r in contact['details']),max(r['length_range'][1] for r in contact['details'])]
light=read('light-H2')
assert all(not q['invalid'] for q in light.values())
assert max(np.linalg.norm(np.array(q['sun'])-np.array(q['world'])) for q in light.values())<1.e-5
assert np.allclose(light['test']['iris'],[.6,.4,-.3]) and light['controller']['sun'][0]>.78
shots=read('B1-shots-100');shots.update(read('B1-shots-100-3'))
for tag in ['R0','C1','H2']:
 assert shots==read(tag+'-shots-100-16')
 assert read('performance-B1')==read('performance-H2')
for n,k in shots.items():
 for tag in ['R0','B1','C1','H2']:
  with (d/(tag+'-'+n+'.png')).open('rb') as f:header=f.read(24)
  assert list(struct.unpack('>II',header[16:24]))==k[:2]
movie=d/'基石少女-V55-H2-动态对照.mp4'
capture=cv2.VideoCapture(str(movie))
assert capture.get(5)==24 and (capture.get(3),capture.get(4))==(1400,928)
count=0
while True:
 ok,frame=capture.read()
 if not ok:break
 assert frame.std()>10
 count+=1
assert count==96
capture.release()
page=d/'基石少女-V55-脸发对照.html'
src=page.read_text('utf8')
media=json.loads(src.split('const images=',1)[1].split(', $=id',1)[0])
assert len(media)==70 and base64.b64decode(media['movie'].split(',')[1])==movie.read_bytes()
for k,m in media.items():
 if k=='movie':continue
 buf=base64.b64decode(m.split(',')[1],validate=True)
 assert buf[:2]==b'\xff\xd8' and buf[-2:]==b'\xff\xd9'
report=dict(file_coverage='V55 H2 Blender, static Cycles, embedded comparison and movie. Not realtime WebGL or novel mocap.',source=b['file_sha256'],candidate=h['file_sha256'],hashes={x.name:sha(x) for x in (movie,page,d/'基石少女-V55-H2-原片对照.jpg')},C1_geometry_matches_B1=True,H2_changes=changed,frames=len(u['frames']),visible=u['visible'],seam_max_mm=u['seams']['max_mm'],contacts=s,active_edge_ratio_excluding_lt_0_1mm=ranges,verified_shots=len(shots),image_count=len(media)-1,video_frames=count,video_fps=24)
(a/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print(report)
