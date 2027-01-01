from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[R/'复核说明.md']
for k in ['Tools','Bridge','Audit','Mapping']:
 for p in (R/k).iterdir():
  if p.is_file() and p.suffix not in ('.log','.tmp') and p.name not in ['B1sub0.json','B1sub1.json','B1_test.json','look14.py','probe14.py','pack14.py']:files.append(p)
files.extend(R/'Review'/f'{v}-{i}.webp'for v in ('A1','B1')for i in range(15))
hashes={p.relative_to(R).as_posix():sha(p)for p in files}
out={f.name:sha(f)for f in [*list((R/'Blender').glob('*.blend')),*list((R/'Delivery').glob('*.html'))]}
assert len(out)==2 and '3e3c9472d6cfe9b0a4275317b029756b71752364b0e0e61f0f51335b53e30824'in out.values()
r=dict(edition='V53.14-B1',control='V53.13-A1',external=out,contents=hashes)
z=R/'Delivery/基石少女-V53.14-复核记录与MCP预览.zip'
with ZipFile(z,'w',ZIP_DEFLATED,compresslevel=4)as h:
 for p in files:h.write(p,p.relative_to(R).as_posix())
 h.writestr('receipt.json',json.dumps(r,indent=2,ensure_ascii=False))
with ZipFile(z)as h:
 assert not h.testzip()
 assert all(hashlib.sha256(h.read(n)).hexdigest()==v for n,v in hashes.items())
 print(len(h.namelist()),z.stat().st_size,sha(z))

