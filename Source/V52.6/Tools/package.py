from pathlib import Path
import hashlib,json,zipfile
D=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b=json.loads((D/'Audit/build.json').read_bytes())
a=json.loads((D/'Audit/check.json').read_bytes())
assert b['sha256']==a['blend']==sha(D/'Blender/V52.6-基石少女.blend')
assert not a['external_images'] and len(a['packed'])==11
assert len(a['stats'])==24 and not any(s['hits'] for k,s in a['stats'].items() if not k.endswith('H0'))
for k,d in b['inputs'].items():assert sha(D/'Tools'/k)==d
assert len(list((D/'Delivery').glob('*.png')))==6
assert len(list((D/'Review').glob('*.webp')))==160
assert len(list((D/'Delivery').glob('*.html')))==1
target=D/'Delivery/基石少女-V52.6-胸扣与贴合工程.zip'
assert json.loads((D/'Audit/sections.json').read_bytes())['sha256']==a['blend']
assert json.loads((D/'Mapping/handoff.json').read_bytes())['blend']==a['blend']
for j in ['mount','delta']:
 assert json.loads((D/('Audit/'+j+'.json')).read_bytes())['sha256']==a['blend']
mount=json.loads((D/'Audit/mount.json').read_bytes())['triangle_pairs']
assert len(mount)==18 and all(min(g.values())>0 for g in mount.values())
files=[D/'README.md']
for folder in ['Tools','Web','Blender','Mapping','Audit','References','Review','Delivery']:
 for p in sorted((D/folder).iterdir()):
  if p.is_file() and p.suffix in ('.py','.ps1','.html','.js','.svg','.png','.webp','.npz','.blend','.json','.md'):
   assert not p.is_symlink()and p.resolve().is_relative_to(D)
   files.append(p)
manifest={p.relative_to(D).as_posix():sha(p)for p in files}
with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in files:
  z.write(p,'V52.6/'+p.relative_to(D).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix in ['.blend','.npz','.png','.webp']else zipfile.ZIP_DEFLATED)
 z.writestr('V52.6/Audit/manifest.sha256',''.join(x+'  '+k+'\n'for k,x in manifest.items()))
test=D/'Temp/Unpacked';test.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(target)as z:
 assert z.testzip() is None
 for k,h in manifest.items():
  p=Path(z.extract('V52.6/'+k,test))
  assert sha(p)==h
print('PASS ZIP',len(files),target.stat().st_size,sha(target),flush=True)
