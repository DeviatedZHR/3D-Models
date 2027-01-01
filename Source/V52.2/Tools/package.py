from pathlib import Path
import json,zipfile,hashlib
D=Path(__file__).resolve().parents[1]
hashof=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads((D/f).read_bytes())
info=read('Audit/build.json');checks=read('Audit/reopen.json')
assert info['sha256']==checks['blend']==hashof(D/'Blender/V52.2-基石少女.blend') and len(info['scenes'])==12
assert all(hashof(D/f)==h for f,h in info['inputs'].items())
assert set(checks['stats'])=={'S2','F1','F2','F3'}
for k,c in checks['stats'].items():
 assert not c['body_self'] and not c['dress_self'] and not c['new'],(k,c['new'])
h={'stage':'static_fit_review','base':'V52.1 / S2','selected':None,'default_preview':'F2','E2_body_reference':'S2','old_contact_cache_allowed':False,'checks':'Audit/reopen.json','sections':'Audit/sections.json','controls':info['art'],'invalidated':['shoulder contact shells','dress waist and armhole bindings requiring validation','body collision caches','prior fitting and shoulder pins','dynamic state and shading bakes'],'unchanged_bone_count':156,'runtime_exported':False}
(D/'Mapping/handoff.json').write_text(json.dumps(h,indent=2,ensure_ascii=False),'utf8')
files=[D/'README.md']
for folder in ['Body','White','Shoulder','Tools','Audit','Mapping','Blender','Delivery','Web']:
 for p in sorted((D/folder).iterdir()):
  if p.is_file() and p.suffix in ['.json','.md','.npz','.npy','.blend','.py','.html','.png','.js','.ps1'] and p.name not in ['inspect522.py','modcheck.py']:files.append(p)
assert sum(f.parent.name=='Delivery' for f in files)==6
assert all(f.is_file() and f.resolve().is_relative_to(D) and not f.is_symlink() for f in files)
out=D/'Delivery/基石少女-V52.2-服装与体态工程.zip'
test=D/'Temp/PackageTest'
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED)as z:
 for p in files:
  z.write(p,'V52.2/'+p.relative_to(D).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix in ['.npz','.png','.blend'] else zipfile.ZIP_DEFLATED)
 z.writestr('V52.2/Audit/manifest.sha256',''.join(hashof(f)+'  '+f.relative_to(D).as_posix()+'\n'for f in files))
with zipfile.ZipFile(out)as z:
 assert z.testzip()==None
 test.mkdir(exist_ok=False)
 for p in files:
  dest=Path(z.extract('V52.2/'+p.relative_to(D).as_posix(),test))
  assert hashof(dest)==hashof(p)
print('verified',len(files),out.stat().st_size,hashof(out))

