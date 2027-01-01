"""Extract untouched four-camera frames and retain their source positions."""
import json,shutil
from pathlib import Path
p=Path(__file__).resolve().parent
info=json.loads((p/'Audit48.json').read_bytes())
dest=p/'Scratch/Guide48';dest.mkdir(exist_ok=True)
keep=[]
for i,r in enumerate(info['frames']):
 if r['id']=='guide':
  assert r['frame']==len(keep)+1
  shutil.copyfile(p/'Scratch/Audit48'/f'frame{i:04}.jpg',dest/f'frame{len(keep):04}.jpg')
  keep.append(dict(**r,sourceIndex=i))
assert len(keep)==57
info.update(receipt={'guide':info['receipt']['guide']},count=len(keep),frames=keep)
(p/'Guide48.json').write_text(json.dumps(info,ensure_ascii=False),'utf8')
