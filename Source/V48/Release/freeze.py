"""Hash solver inputs, labels and source for the held-out protocol."""
import json,sys,hashlib,datetime as dt
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
files=['Engine/'+n+'.py' for n in 'bake48 build contact joint48 legacy48 membrane pose refit seat skin stocking48 surface47 tissue'.split()]
files+=['Anatomy/'+x for x in ['drive.py','rings.npz','body.npz','shorts.npz']]
files+=['Engine/props.json','Blind/reserve.json','Motion/rig156.json','Site/assets/character.glb.gz']
s={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in files}
manifest=p/'frozen.json'
if not manifest.exists() and 'create' in sys.argv:
 r=dict(time=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(),fileSHA256=s,heldOut=['113_15','13_09'],tested_at_freeze=False)
 manifest.write_text(json.dumps(r,indent=1),'utf8')
assert json.loads(manifest.read_bytes())['fileSHA256']==s
print('solver fixed',len(s),hashlib.sha256(manifest.read_bytes()).hexdigest())
