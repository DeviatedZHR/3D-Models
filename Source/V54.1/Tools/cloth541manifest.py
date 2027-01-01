import json,numpy as np,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1]
get=lambda p:json.loads((r/p).read_text('utf8'))
sha=lambda p:hashlib.sha256((r/p).read_bytes()).hexdigest()
blend=sha(next((r/'Blender').glob('*.blend')))
roll=get('Audit/cloth541roll.json')
assert roll['roll_sha']==sha('Tools/roll541.npz')
files=['Audit/cloth541'+s+'.json'for s in ['final','rollframes','density','roll','grain','atlas','phase']]+['Review/cloth541-UV.png','Tools/roll541.npz','Tools/roll541guard.npz','Temp/clothUV_R0937.npz']
for f in files[:3]:assert get(f)['sha256']==blend,f
x=get(files[0]);x.pop('sha256')
assert all(abs(value-width/(span*1000))<1e-5 for entry in x.values()for width,span,value in entry["driver"])
assert len(x)==12 and x['0937']['atlas_tag'] in ('R0937','H0937')
assert not sum(entry['frame_max_nonpositive'] for entry in x.values())
d=get(files[1])['frames'];assert len(d)==172
a=np.array([r['edge_scale_by_area']for r in d])
print(len(d),a.min(0),a.max(0),flush=True)
print('F130',d[130],flush=True)
print('Peak',max(d,key=lambda x:x['area_pct_any_edge_half_or_double']),flush=True)
a=get('Audit/cloth541atlas.json')
assert all(not (v['overlap']+v['nonpositive']+v['out_of_bounds']) for v in a.values())
if x['0938'].get('static_fit'):
 files+=['Audit/cloth541static.json','Audit/cloth541footprint.json','Tools/foot0938.npy','Tools/foot0939.npy']+[f'Tools/static{k}.npz'for k in ('0938','0939','0941','0942')]
 rep=get('Audit/cloth541static.json');assert rep['sha256']==blend
 print(rep['summary'])
if x['0940'].get('static_fit'):
 files+=['Audit/cloth541fitreview.json','Tools/fitWeave.py','Tools/fitWeave.npz','Audit/cloth541fitlock.json','Tools/fitSheen.py','Tools/fitSheen.npz']
 assert get('Audit/cloth541fitlock.json')['sha256']==blend
 f=get('Audit/cloth541fitreview.json')
 assert f['sha256']==blend and f['0940']['static_trial']['after_face_frames']==0
 assert not f['0940']['static_trial']['new_bad_face_frames']
 print(f['0940']['static_trial'])
cuff={}
if x['0941']['atlas_tag'].startswith('CF'):
 files+=['Audit/cloth541cuffframes.json','Audit/cloth541cuff.json','Tools/cuff541.npz']
 for k in ('0941','0942'):
  files += ['Temp/clothCuff_'+k+'.npz','Temp/clothUV_CF'+k+'.npz','Temp/clothFlow_CF'+k+'.npz']
  fold=get('Audit/cloth541cuffframes.json')
  assert fold['sha256']==blend and x[k]['atlas_tag']=='CF'+k
  rows=fold['folds'][k]
  assert len(rows)==172
  h=np.array([v['grain_scale_by_area']for v in rows])
  cuff[k]=dict(frames=len(rows),triangles=rows[0]['triangles'],seam_max_mm=max(r['seam_max_mm']for r in rows),nonpositive=max(r['nonpositive']for r in rows),min_scale=h.min(),max_scale=h.max(),peak_outside_area_pct=max(r['area_pct_any_edge_half_or_double']for r in rows))
  assert cuff[k]['nonpositive']==0
  assert cuff[k]['seam_max_mm']<.001
  print(k,cuff[k])
if x['0937']['atlas_tag']=='H0937':
 files+=['Audit/cloth541hood.json','Temp/clothUV_H0937.npz','Temp/clothUV_H0943.npz','Temp/clothHoodDye.npz','Tools/cloth541hood.py','Tools/hood541.py']
 hood=get('Audit/cloth541hood.json');assert hood['sha256']==blend
 info=hood['summary'];print('0943',info)
 assert info['frames']==172 and info['nonpositive']==0 and info['out_of_range_edges']==0
 assert info['max_seam_mm']<.001 and info['min_normal_alignment']>0
 assert max(v['area_pct_any_edge_half_or_double']for v in d)==0
out={'sha256':blend,'folds':cuff,'material_artifacts_sha256':{p:sha(p)for p in files},'lapel_130':d[130],'peak_outside_area_pct':max(x['area_pct_any_edge_half_or_double']for x in d)}
(r/'Audit/cloth541manifest.json').write_text(json.dumps(out,indent=2),'utf8')
print(blend)
