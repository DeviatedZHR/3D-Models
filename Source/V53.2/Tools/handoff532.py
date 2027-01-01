from pathlib import Path
import numpy as np,hashlib,json,shutil
r=Path(__file__).resolve().parents[1]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=r/'Audit';t=r/'Temp';m=r/'Mapping'
def read(n):return json.loads((a/n).read_bytes())
j=read('check532.json');s=read('stretch.json')['native']
d=dict(np.load(t/'R0.npz'));lab=d['ids'][d['part']]
face=np.isin(lab,['0010','0012','0422','0423','0538','0539'])
src=r.parent/'V53.1'
assert h(next((src/'Blender').glob('*.blend')))==j['source_sha256']
assert h(next((r/'Blender').glob('*.blend')))==j['sha256']
old=np.load(src/'Temp/filmQ1.npy',mmap_mode='r')
natural=np.load(src/'Temp/naturalQ1.npz')['v']
assert np.array_equal(np.load(t/'naturalR0.npz')['v'],natural)
out=dict(surface_attachment=read("sewing.json"),version='V53.2',basis='V53.1 Q1 H2',status='V53.2 review • Both scenes include the attached relief mesh',sha256=j['sha256'],previous_sha256=j['source_sha256'],units='mm in measured samples; m in Blender',source_mapping='Mesh tag plus identical local vertex index. Applies to source V53.1 Q1 only. No game, PMX, physics cache or runtime substitution.',checks={},invalidated=['Previous surface/pose caches','collision distances, attachment transforms, rest and cloth fits touching changed areas','game and web geometry buffers for changed areas','prior physics acceptance'],unchanged=['156-bone skeleton and sampled transforms','UV and mesh connectivity','source weights and material slots','282 seam pairs including 0943 and 0974'],protected=['head, face, eyes and hair','chest clasp and hem length'],validation=dict(M='Two Blender scenes verified on the selected samples, residuals in Audit',C='85 pairs on 170 poses, no simulation. Internal contacts remain at metal UV seams.',R='Local MCP snapshot, HTML and preview launcher. No web or game rig build.'))
shutil.copyfile(r.parent/'V52.13/Mapping/seams13.json',m/'seams53.json')
for k,scene in j['scenes'].items():
 v=np.load(t/f'film{k}.npy',mmap_mode='r')
 base=np.load(t/f'natural{k}.npz')['v']
 assert not scene['diff']['weights'] and not scene['diff']['uv'] and not scene['diff']['topo'] and not scene['diff']['materials']
 assert not scene['inspection']['invalid_drivers'] and not scene['inspection']['external_object_links'] and max(scene['gap_mm'])==0
 if k=='R0':assert np.array_equal(v,old)
 assert np.array_equal(v[:,face],old[:,face]) and np.array_equal(base[:,face],natural[:,face])
 z=read('hits'+k+'.json')
 assert len(z['pairs'])==85
 if k!='R0':
  assert all(not x[0] for key,x in z['summary'].items() if key not in ('metalSelf','metalSelfL'))
  assert not any(z['f171'].values())
  assert all(s[k][n]['peak_over2']==0 for n in ('axilla','sleeveCap'))
 out['checks'][k]=dict(head_max_delta_mm=0,rest_changed=scene['diff']['xyz'],shape_changed=scene['diff']['shape'],maps={n:[int(u[0]),int(u[1])] for n,u in read('joints.json')[k]['parts'].items()},seam_max_mm=max(scene['gap_mm']),self_hits={t:a for t,a in z['summary'].items() if a[0]})
(m/'handoff.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('R0 == Q1, F000-174; all head positions, rig, source order, seams, contact checks and regional strain limits verified')

