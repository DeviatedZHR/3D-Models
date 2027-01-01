"""Freeze the previous runtime payload before changing any current or offline motion asset."""
from pathlib import Path
import hashlib,json,shutil
p=Path(__file__).resolve().parent
site=p.parent/'Site';assets=site/'assets'
v=assets/'v47'
if __name__=='__main__':
 assert not v.exists()
 v.mkdir()
 m={}
 for group in ('lab','cross','moves'):
  for row in json.loads((assets/group/'clips.json').read_bytes()):
   k=row['id'];assert k not in m
   for part in ('pose','collision','body','caps'):
    f=assets/group/(k+'-'+part+'.gz');shutil.copyfile(f,v/f.name)
   m[k]=dict(**row,group=group)
 assert len(m)==17
 for name in ['interactive-body.gz','interactive-overlay.gz','legacy-body.gz','legacy-overlay.gz']:
  shutil.copyfile(assets/name,v/name)
 (v/'clips.json').write_text(json.dumps(list(m.values()),ensure_ascii=False,indent=1),'utf8')
 def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
 out={'files':{f.name:sha(f)for f in sorted(v.glob('*'))},'model':sha(assets/'anatomy.gz'),'size':{}}
 for t,k in [(site,'site'),(site/'offline','offline'),(assets,'assets')]:
  out['size'][k]=sum(f.stat().st_size for f in t.rglob('*')if f.is_file() and not f.is_relative_to(v))
 (p/'original47.json').write_text(json.dumps(out,indent=1),'utf8')
 print('Original',len(out['files']),out['size'])
