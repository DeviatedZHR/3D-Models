from pathlib import Path
import json,zipfile,hashlib,os
from PIL import Image
from datetime import datetime,timezone,timedelta
root=Path(__file__).resolve().parents[1]
os.chdir(root)
delivery=Path('Delivery')
audit=Path('Audit')
def get(p):return json.loads(Path(p).read_text('utf8'))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return dict(file=p.as_posix(),bytes=p.stat().st_size,sha256=h.hexdigest())
imgs=sorted(delivery.glob('0*.png'));assert len(imgs)==8
for i,p in enumerate(imgs):
 assert str(i+1).zfill(2)==p.name[:2]
 with Image.open(p) as im:assert im.width>=1360 and im.height>=1900;im.verify()
C1=next(Path('Blender').glob('*.blend'));B1=next(Path('../V53.14/Blender').glob('*.blend'))
base=digest(B1);cand=digest(C1)
assert cand['sha256']=='6fd8b1ce579834748e738320d56b0b54a109c6181985354d33c84c47dae778ac' and cand['bytes']==140425399
assert base['sha256']=='3e3c9472d6cfe9b0a4275317b029756b71752364b0e0e61f0f51335b53e30824'
timegrid=[];errors=[]
for i in ('0','1'):
 a=get(audit/f'C1sub{i}.json')
 assert a['sha']==cand['sha256']
 timegrid+=a['rows'];errors+=a['issues']
timegrid.sort(key=lambda x:x['frame'])
v=get(audit/'vis15.json');r=get(audit/'vis15Full.json');c=get(audit/'vis15Repeat.json')
assert [t['frame']for t in timegrid]==[i/8 for i in range(1369)]==[t['frame']for t in v['rows']]
assert not errors
assert v['rays']==sum(x['tested']for x in v['rows'])==255849310
assert v['total']==sum(len(x['flags'])for x in v['rows'])==r['tested']==len(r['seen'])+len(r['occluded'])==568
assert len(r['seen'])==4 and len(c['C1'])==4 and c['B1']==c['C1']
assert len(get(audit/'C1.json')['frames'])==172
assert len(get('Temp/disk/B1.json')['frames'])==172
assert len(get(audit/'control15.json')['C1']['refs'])==5
glbs=sorted(Path('Mapping').glob('*.glb'))
assert len(glbs)==16
meta={'created':datetime.now(timezone(timedelta(hours=8))).isoformat(),'project':'基石少女 V53.15','version':'C1','state':'pending email review; topology not frozen; no V54','tool':'Blender 5.3.1','source':base,'saved_candidate':cand,'times':len(timegrid),'step':.125,'flagged_collision_times':len(errors),'view_samples':len(v['angles']),'front_facing_rays':v['rays'],'visible_full':r['seen'],'MCP':{'pairs':len(glbs),'scene':'V53.15 · 16  外衣举臂   B1  |  C1','kind':'Static GLB comparison, loaded and checked in Blender. No changes saved to live file.'},'provisional':['Audit/refsB1.json','Audit/testTarget.json','Logs/trace15.log','Logs/fit15.log'],'delivery':[digest(p)for p in [*imgs,*delivery.glob('*.pdf'),*delivery.glob('*.html')]]}
def pack(path,files):
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for p,entry in files:z.write(p,entry)
 with zipfile.ZipFile(path,'r')as z:
  assert not z.testzip()
  assert len(z.infolist())==len(set(z.namelist()))==len(files)
 print(path,len(files),path.stat().st_size,flush=True)
mobile=delivery/'基石少女-V53.15-手机对照图.zip'
pack(mobile,[(p,p.name)for p in imgs])
meta['delivery'].append(digest(mobile))
(audit/'receipt.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
materials=[]
for folder in ['Audit','Tools','Bridge','Mapping']:
 for f in sorted(Path(folder).glob('*')):
  if f.is_file() and f.suffix in ['.py','.html','.json','.csv','.txt','.npz','.glb','.ps1']:materials.append((f,f.as_posix()))
materials+=[(Path('复核说明.md'),'复核说明.md'),(Path('复现索引.md'),'复现索引.md'),(Path('Temp/disk/B1.json'),'Audit/B1.json')]
for f in ('fit15','trace15','evalC1','evalB1','sub15','occ15','visFull15','repeat15','verify15','jump15','match15','showGL','showVerifyC1','showVerifyB1'):
 p=Path('Temp')/(f+'.log')
 materials.append((p,'Logs/'+p.name))
outputs=delivery/'基石少女-V53.15-复核记录与MCP预览.zip'
pack(outputs,materials)
meta['delivery'].append(digest(outputs))
Path('receipt.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
