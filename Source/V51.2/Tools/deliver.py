"""Deliver portable static selections with a verified digest list. Source processes need the D:/model tree."""
from pathlib import Path
import zipfile,hashlib,json,sys
from PIL import Image
import numpy as np
d=Path(__file__).resolve().parents[1];root=d.parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
ao=d/'Audit';e=d/'Editable';des=read(ao/'design.json')
r=read(ao/'studio.json')
assert sha(d/'Blender'/r['blend'])==r['sha256']
for tag in ['game','master']:
 a=read(e/(tag+'-verify.json'));assert a['output_sha256']==sha(e/(tag+'.blend'))
 assert a['rig_basis_old_shapes_weights_uv_topology_modifiers_unchanged']
 for k in des:
  n='fit-'+k+'.npz'
  assert a['targets'][n]==des[k]['sha256']==sha(d/'Temp'/n)
p=read(ao/'project.json')
assert not p['baseline']['content_issues']
assert not p['candidate']['baseline_switch']
proof=(d/'Temp/test.dump').read_text('utf8')
assert 'PASS 144 panels' in proof
assert len(read(ao/'plates.json'))==38
pic=list((d/'Delivery').glob('*.png'));assert len(pic)==2
for f in pic:
 with Image.open(f)as im:
  im.load();assert im.size==(2400,1660)
check={}
for path in sorted((d/'Review').glob('detail-*.webp')):
 # Compare exact framing of the separate double-resolution render against area coverage of the original.
 src=d/'Review'/path.name[7:]
 with Image.open(path) as aa,Image.open(src) as bb:
  a=np.asarray(aa.getchannel('A'),float).reshape(542,2,3264,2).mean((1,3))
  b=np.asarray(bb.getchannel('A'),float)[218:760]
  v=float(np.sum((a>127)!=(b>127))/np.sum(b>127))
  assert v<.01,(src,v)
  check[path.name]=v
assert len(check)==6
put(ao/'viewer.json',dict(test=proof.split('data-ready=')[-1].split('>')[1].split('<')[0],detail_relative_alpha_mismatch=check,full_views=96,reference_views=16,camera_original_px_per_mm=.6,detail_px_per_mm=1.2))
sel={'README.md':d/'README.md'}
for pat in ('Delivery/*.html','Delivery/*.png','Blender/*.blend','Editable/game.blend','Editable/*.md','Editable/*.py','Editable/*.json','Body/*.npz','Temp/fit-*.npz','Tools/*.py','Web/*.py','Web/*.js','Web/*.ps1','Web/*.html','Audit/*.py','Audit/*.json'):
 for f in d.glob(pat):
  if f.name=='project.json':continue
  sel[f.relative_to(d).as_posix()]=f
assert len([k for k in sel if k.endswith('.blend')])==2
meta={'version':'V51.2','state':'M static review scope only / C untested / R untested','baseline':'V48','switch':False,'control':'V51.1/Temp/fit-1.npz','control_unchanged':sha(root/'V51.1/Temp/fit-1.npz')==des['D1']['sha256'],'input_count':128,'note':'No topology edits, no new panels, no changed seams. 0943 and 0974 unchanged. 0975 follows torso on E2 and E3 only. Original mapping applies to indices only. No new dynamic export. Do not use previous fit, contact or displacement caches.','old_work_review':len(p['baseline']['unexpected']),'baseline_quick_sha_checks':p['baseline']['hashes'],'baseline_content_issues':p['baseline']['content_issues'],'mapped_game':'Editable/game.blend','local_master_sha256':sha(e/'master.blend'),'master_incomplete_attachment_count':55,'upstream':{k:sha(root/k)for k in ['V50.1/Blender/bridge.npz','V51.1/Temp/tri.npz','V51.1/Body/body-D.npz','V51.1/Blender/V51.1-三套试衣.blend','V51/Audit/refs.json','V49/Rig/rig156.json']},'files':{n:sha(f)for n,f in sorted(sel.items())}}
assert meta['control_unchanged']
mf=d/'Mapping/handoff.json';put(mf,meta);sel['Mapping/handoff.json']=mf
zipname=d/'Delivery/基石少女-V51.2-试衣工程与核验.zip'
with zipfile.ZipFile(zipname,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
 for name,f in sel.items():z.write(f,'V51.2/'+name,compress_type=zipfile.ZIP_STORED if f.suffix in ['.blend','.png','.npz'] else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(zipname) as z:
 assert len(z.namelist())==len(sel)
 for n,f in sel.items():
  assert hashlib.sha256(z.read('V51.2/'+n)).hexdigest()==sha(f)
print(zipname.name,len(sel),zipname.stat().st_size,sha(zipname),check)

