"""Pack first-stage deltas and measurements. The working files and previous releases remain in place."""
import hashlib,json,zipfile,re,posixpath
from pathlib import Path
D=Path(__file__).resolve().parent
zpath=D/'Delivery/基石少女-V50.1-绑定差量与实渲复核.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads((D/p).read_bytes())
names=set()
def include(prefix,items):
 for a in items.split():
  found=[p for p in (D/prefix).glob(a) if p.is_file()]
  assert found,(prefix,a)
  for p in found:names.add(p.relative_to(D).as_posix())
include('.','README.md patch.npz base.py geometry.py readout.py tailor.py calibrate.py solve.py handoff.py audit.py report51.py bundle51.py')
include('Frames','log.json')
include('Audit','*.csv')
include('Mapping','*.json *.npz *.csv')
include('Inner','README.md make.py build_map.py fix.py patch.npz support.npz verify.py skirt_check.py layers.py notes.py basis.py audit.csv audit-gradient.csv audit-inputs.json skirt.csv layers.csv layers.json')
include('Blender','asset.py derive.py shots.py audit_locked.py README.md bridge.json bridge.npz *-build.json *-locked.json results.json samples.json Render/*.json Render/*.png')
include('Browser','*.py *.js README.md camera.json index.html Stills/*.jpg Stills/*.json Stills/*.png Stills/*.csv Native/*.jpg Native/*.png Native/*.json')
assert not any(n.endswith('.blend')or '..'in n for n in names)
for f in names:
 if f.endswith('.py'):compile((D/f).read_bytes(),f,'exec')
for k,d in get('Mapping/handoff.json')['candidate_inputs'].items():
 assert k in names and sha((D/k).read_bytes())==d,k
for k in ['master','game']:
 assert get('Blender/'+k+'-locked.json')['protected_ok']
refs=re.findall('(?:src|href)="([^"]+)"',(D/'Browser/index.html').read_text('utf8'))
missing=[s for s in refs if not s.startswith(('#','data:','https:'))and posixpath.normpath('Browser/'+s)not in names]
assert not missing,missing
checks=''.join(sha((D/f).read_bytes())+'  '+f+'\n'for f in sorted(names))
with zipfile.ZipFile(zpath,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for name in sorted(names):z.write(D/name,'V50.1/'+name)
 z.writestr('V50.1/SHA256SUMS.txt',checks)
with zipfile.ZipFile(zpath)as z:
 assert z.testzip()is None
 for line in checks.splitlines():
  h,f=line.split('  ',1)
  assert sha(z.read('V50.1/'+f))==h
 print('OK',len(z.namelist()),'entries',len(refs),'refs',zpath.stat().st_size,'bytes',sha(zpath.read_bytes()))
