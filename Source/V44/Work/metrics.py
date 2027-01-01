from pathlib import Path
import json, numpy as np, html, hashlib,os
p=Path(__file__).resolve().parent
r=p.parent/'Review'
def result(name):
 s=(p/'Scratch'/(name+'.out')).read_text('utf8',errors='ignore')
 return json.loads(html.unescape(s.split('RESULT',1)[1].split('ENDRESULT')[0]))
def write(name,a):
 (r/(name+'.json')).write_text(json.dumps(a,ensure_ascii=False,indent=2),'utf8')
data={}
for name in []:
 a=result(name);assert a['error']==[]
 write(name,a)
for ver in [43,44]:
 site=p.parents[1]/('V'+str(ver))/'Site'
 asset=site/'assets'
 files=[site/'studio.css',site/'start.js',site/'index.html']
 pkg=sum((asset/f).stat().st_size for f in ['model.json','character.glb.gz','motion.gz','Iris.png','FaceNeutral.png','FaceSDF.png','Material_lower_body.webp','Material_upper_body.webp']+(['surface.gz','wings.bin'] if ver==43 else ['surface.gz','wings.bin','contacts.gz']))
 boot=sum(f.stat().st_size for f in files)
 offline=boot+sum((site/'offline'/f).stat().st_size for f in ['boot.js','core.js'])
 server=boot+(site/'vendor/three.js').stat().st_size+sum(f.stat().st_size for f in (site/'src').glob('*') if f.suffix in ['.glsl','.js'])+pkg
 values={'asset':pkg,'http':server,'file':offline,'modes':[]}
 data[ver]=values
 for pet in range(4):
  tag='final%d%d'%(ver,pet)
  a=result(tag);s=a['stats']
  assert a['err']==0 and s['assets']['bytes']+s['textureTransfers']==pkg
  (r/(tag+'.json')).write_text(json.dumps(a,separators=(',',':')),'utf8')
  values.update(device=s['device'],agent=a['agent'],draw=s['calls'],tri=s['triangles'],texture=s['textureBytes'],geometry=s['geometryBytes'],aa=s['antiAlias'],cleanup=a['disposed'])
  for seq in a['seq']:
   f=np.array([row[:6]for row in seq['samples']])
   w,h,draw=np.median(f[:,3:6],axis=0).astype(int).tolist()
   assert f[:,3].min()==f[:,3].max() and f[:,4].min()==f[:,4].max() and draw==s['calls']
   duration=seq['ms']/1000
   gpu=seq['gpu']
   rec=dict(view=seq['mode'],duration=round(duration,3),frames=len(f),width=w,height=h,draw=draw,heap=seq['heap'],ready=s['readyMs'],fps=round(1000/f[:,0].mean(),2),p95=round(np.percentile(f[:,0],95),2),p99=round(np.percentile(f[:,0],99),2),cpu=round(f[:,1].mean(),3),anim=round(f[:,2].mean(),3),gpu=round(np.mean(gpu),3) if gpu else None)
   values['modes'].append(rec)
   print(ver,rec)
 values['time']=sum(b['duration'] for b in values['modes'])
 assert values['time']>60
assert data[43]['device']==data[44]['device']
for a,b in zip(data[43]['modes'],data[44]['modes']):
 assert (a['width'],a['height'])==(b['width'],b['height'])
write('metrics',data)
