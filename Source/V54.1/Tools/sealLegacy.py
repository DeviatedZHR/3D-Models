import json,hashlib,os
from pathlib import Path
root=Path('..')
F=root/'V53.16';at=F/'Temp';l=at/'study_188b7f9212';r=at/'study_41960f132c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={p.name:sha(p)for p in sorted(l.glob('*.npz'))if (r/p.name).is_file() and sha(p)==sha(r/p.name)}
d=dict(left=l.as_posix(),right=r.as_posix(),matching=len(files),bytes=sum((l/p).stat().st_size for p in files),index=files,current={b.name:sha(b)for b in (F/'Blender').glob('*.blend')})
print(d['current'],d['matching'],d['bytes'])
Path('Temp/sealed/check5316.json').write_text(json.dumps(d),'utf8')
