"""Read-only verification of all rendered views, data and static comparison models.
Run after python Tools/show15.py and Tools/gl15.py.
"""
from pathlib import Path
import sys,json,hashlib,struct
import numpy as np
import gl15 as gl
from PIL import Image
R=Path(__file__).resolve().parents[1]
A=R/'Audit';T=R/'Temp'
def sha(file):
 return hashlib.sha256(file.read_bytes()).hexdigest()
def get(file):
 return json.loads(file.read_text(encoding='utf8'))
def view(file,size):
 with Image.open(file) as im:
  assert im.size==size and im.format=='WEBP',file
  im.load()
def report():
 # All C1 outputs must be newer than the final evaluated garment, never a previous trial.
 cache=[T/('C1'+suffix) for suffix in ['.npy','_coat.npz','_dress.npz','_extra.npz','_bones.npz']]
 final=max(q.stat().st_mtime_ns for q in cache)
 produced=list((R/'Review').glob('showC1-*.webp'))+list((R/'Mapping').glob('*15.glb'))+[A/f'show{mode}C1.{ext}' for mode,ext in [('Occ','json'),('Shoulder','json'),('Low','json'),('Upper','json'),('Rim','csv')]]
 master=next((R/'Blender').glob('*.blend'))
 # Library attribution may update NTFS time on the saved project. Confirm
 # the content against the independent readback audit. Direct renders started
 # after the candidate's first body cache was written, while the other tracks
 # were still being exported.
 fingerprint=sha(master)
 assert fingerprint == get(A/'readback.json')['blend'][master.name]
 blendTime=cache[0].stat().st_mtime_ns
 direct=list((R/'Review').glob('showC1-t*.webp'))+[A/f'show{mode}C1.json'for mode in ('Low','Shoulder')]
 assert len(direct)==10
 stale=[p.name for p in produced if p.stat().st_mtime_ns<(blendTime if p in direct else final)]
 assert not stale,stale[:8]
 d={'Blender_candidate':{master.name:fingerprint},'C1_inputs':{p.name:sha(p) for p in cache},'source':'Orthographic geometry and calibrated PMX engineering poses. References use the V53.10 project cache. These are not native game clips.','views':{},'static_pairs':[]}
 ids=['D','B1','C1','X']
 for key in ids:
  base={'D':'V53.12','B1':'V53.15','C1':'V53.15','X':'V53.12'}[key]
  prior=R.parent/base
  p=prior/'Review';prefix='show'+key+'-'
  j=get(prior/f'Temp/showJ{key}.json');assert np.asarray(j).shape==(172,23,3)
  for f in range(172):
   file=p/(prefix+'m'+str(f)+'.webp')
   if key in ('D','X'):
    ref=R.parent/f'V53.10/Review/{key}-m{f}.webp'
    if ref.is_file():file=ref
   view(file,(448,663))
  summary=d['views'][key]={'full_frames':len(j),'joints':len(j[0])}
  for f in range(172):view(R/f'Review/show{key}-j{f}.webp',(585,535))
  assert np.array(get(T/f'showJacket{key}.json')).shape==(172,23,3)
  summary.update(jacket_frames=172)
  if key in ('D','X'):continue
  for f in range(172):view(R/f'Review/show{key}-u{f}.webp',(585,535))
  for mode in 'gicw':
   for angle in range(0,360,45):view((R/'Review' if mode=='i' else p)/(prefix+mode+str(angle)+'.webp'),(518,790))
  for angle in range(0,360,45):view(R/f'Review/show{key}-t{angle}.webp',(780,1190))
  for mode in ('Torso','Jacket'):
   q=np.array(get(R/f'Temp/show{mode}{key}.json'));assert q.shape==(172,23,3)
   assert np.array_equal(q,get(R/f'Temp/show{mode}B1.json'))
  assert np.array_equal(j,get(R/f'Temp/showJB1.json'))
  summary.update(upper_frames=172,jacket_frames=172,turntable_views=40)
  raw=get(A/f'showOcc{key}.json');low=get(A/f'showLow{key}.json');up=get(A/f'showUpper{key}.json')
  assert raw['directions']==up['directions']
  w=np.array([raw['rows'][str(i)] for i in range(172)])
  l=np.array([low['rows'][str(i/8)] for i in range(156*8,163*8+1)])
  u=np.array([up['rows'][str(i)] for i in range(172)])
  g=np.array([up['gaps'][str(i)] for i in range(172)])
  assert w.shape==(172,168,7)and u.shape==(172,168)and l.shape==(57,72,2)
  assert np.array_equal(w[156:164,-72:,:][:,:,[1,6]],l[::8])
  assert np.all(g[:,4]+g[:,5]==up['pool'])
  out=summary['visibility']={}
  for label,vals in [('upper_only',u),('shoulder_worn',w[:,:,0]),('waist_worn',w[:,:,1]+w[:,:,6]),('waist_low_subframe',l.sum(2)),('thigh_open_hem',w[:,:,2]),('shorts_projected_mm2',w[:,:,4])]:
   peak=np.max(vals);at=np.unravel_index(np.argmax(vals),vals.shape)
   row={'times':len(vals),'directions':len(vals[0]),'visible_times':int((vals.max(1)>0).sum()),'visible_views':int((vals>0).sum()),'peak':float(peak)}
   if peak:
    row['first_peak']=[156+at[0]/8 if label=='waist_low_subframe' else int(at[0]),(low['angles']if label=='waist_low_subframe' else raw['directions'])[at[1]]]
   out[label]=row
  shoulder=get(A/f'showShoulder{key}.json')
  assert len(shoulder['rows'])==74 and shoulder['angles']==raw['directions']
  ss=[]
  for idx,v in shoulder['rows'].items():
   if float(idx).is_integer():assert np.array_equal(np.asarray(v),w[int(float(idx)),:,0])
   else:ss.append(v)
  q=np.asarray(ss);assert q.shape==(63,168)
  summary['shoulder_subframe']={'noninteger_frames':len(ss),'views':len(q[0]),'peak':int(q.max()),'visible_times':int((q.max(1)>0).sum()),'visible_views':int((q>0).sum())}
  rays={(i,*j,z) for i,j,h in up['flags'] for z in h}
  if key=='B1':baseRays=rays
  summary['upper_grazing']=dict(up['grazing'],gained_vs_B1=len(rays-baseRays),lost_vs_B1=len(baseRays-rays))
  summary['normal_gap_mm']={'pool':up['pool'],'scope':up['selection'],'max_per_frame_p95':float(g[:,2].max()),'max_misses_per_frame':int(g[:,5].max()),'F171':g[171].tolist(),'F037':g[37].tolist(),'F130':g[130].tolist()}
  print(key,json.dumps(summary,ensure_ascii=False),flush=True)
 for key,(frame,pair,angle) in gl.CASES.items():
  path=R/'Mapping'/f'{key}.glb'
  blob=path.read_bytes()
  n=struct.unpack_from('<I',blob,12)[0]
  data=json.loads(blob[20:20+n])
  ns=data['nodes']
  assert tuple(q['extras']['source'] for q in ns)==pair
  assert all(q['extras']['frame']==frame and q['extras']['yaw_deg']==-angle for q in ns)
  counts=[sum(data['accessors'][pr['indices']]['count']//3 for pr in m['primitives']) for m in data['meshes']]
  gl.validate(blob,counts)
  d['static_pairs'].append({'file':path.name,'frame':frame,'angle':angle,'triangles':counts,'sha256':sha(path)})
 assert len(d['static_pairs'])==16
 assert np.array_equal(get(R.parent/'V53.14/Temp/showJB1.json'),get(T/'showJB1.json'))
 old=get(R.parent/'V53.14/Audit/showUpperB1.json');now=get(A/'showUpperB1.json')
 assert all(old[k]==now[k] for k in ['rows','gaps','flags','grazing'])
 d['B1_upper_cross_check']='All counts and distances reproduced from the V53.14 mesh cache.'
 d['B1_inputs']={p.name:sha(p) for p in (R.parent/'V53.14/Temp').glob('B1*.np*')}
 print(len(d['static_pairs']),'GLBs and all images verified')
 (A/'showSummary15.json').write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
if __name__=='__main__':report()
