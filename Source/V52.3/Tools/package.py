from pathlib import Path
import json,zipfile,hashlib
D=Path(__file__).resolve().parents[1]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads((D/f).read_bytes())
a=read('Audit/build.json');b=read('Audit/reopen.json')
assert a['sha256']==b['blend']==sha(D/'Blender/V52.3-基石少女.blend')
assert all(sha(D/n)==h for n,h in a['inputs'].items())
assert len(a['scenes'])==24 and len(b['stats'])==16 and len(b['layers'])==8
for k,v in b['stats'].items():
 assert not v['new'] and not v['pose_new'] and not v['body_self'] and not v['dress_self'] and v['checked']==2330
 assert len(v['seam_targets'])==8
assert len(list((D/'Mapping').glob('*.npz')))==16
r={'stage':'V52.3 / static trial','reference':'V52.2 F2','source':a['source'],'selected':None,'preview':'AG2','wing':a['wings'],'inputs':a['inputs'],'views':206,'bones':156,'scenes':a['scenes'],'A':'Sculpt / re-fit origin','R':'Independent pose + V523_RelaxFit corrections limited to frame 1','parts':b['features'],'seams':['0943','0974'],'seam_count':231,'patch_anchors':43,'recalculate':['0943 and 0974 seam protection','armhole, shoulder, breastplate and cuff contacts','collider, skinning and garment caches','pose corrections for other arm rotations'],'old_cache_valid':False,'release':{'M':'static design review only','C':'static mesh tests only','R':'not exported'},'dynamic_tests':False}
(D/'Mapping/handoff.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),'utf8')
files=[D/'README.md']
for d in ['Blender','Delivery','Mapping','Audit','Hybrid','Lapel','Relax','Tools','Web']:
 files.extend(p for p in sorted((D/d).iterdir()) if p.is_file() and p.suffix in ['.md','.blend','.npz','.json','.png','.html','.py','.js','.ps1'] and p.name!='probe.py')
assert sum(f.parent.name=='Delivery' for f in files)==7
assert all(f.resolve().is_relative_to(D) and not f.is_symlink() for f in files)
path=D/'Delivery/基石少女-V52.3-服装与体态工程.zip'
with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED)as z:
 for f in files:z.write(f,'V52.3/'+f.relative_to(D).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ['.blend','.npz','.png']else zipfile.ZIP_DEFLATED)
 z.writestr('V52.3/Audit/manifest.sha256',''.join(sha(f)+'  '+f.relative_to(D).as_posix()+'\n'for f in files))
test=D/'Temp/Unpacked'
with zipfile.ZipFile(path)as z:
 assert z.testzip() is None
 test.mkdir(exist_ok=False)
 for f in files:
  tmp=Path(z.extract('V52.3/'+f.relative_to(D).as_posix(),test))
  assert sha(tmp)==sha(f)
print('PASS ZIP',len(files),path.stat().st_size,sha(path),flush=True)