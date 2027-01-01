from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *

import pixel16fit
prep=temp/'before_pixel'
prep.mkdir(exist_ok=True)
assert hashlib.sha256(p16.read_bytes()).hexdigest()=='41960f132c568118a1fff964fde16c2fcb19e4e8b4a54ba61c272479667fc12e'
for q in [p16,*audit.glob('*.json'),*temp.glob('pixel16*.npz'),temp/'D1_extra.npz',temp/'D1.npy',temp/'D1_coat.npz',temp/'D1_dress.npz']:
 if not (prep/q.name).exists():shutil.copyfile(q,prep/q.name)
s,o,src=get16()
C.preferences.filepaths.save_version=0
assert o['Facing'].data!=ids(next(x for x in B.scenes if x.get('trial')=='C1'))['Facing'].data
activate(s,171)
pixel16fit.apply(s,o);C.view_layer.update()
C.view_layer.objects.active=o['0940']
assert len(B.scenes)==4 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
bpy.ops.wm.save_as_mainfile(filepath=str(temp/'refined16.blend'),compress=True,relative_remap=False)
assert (temp/'refined16.blend').stat().st_size>100000000
assert hashlib.sha256((prep/p16.name).read_bytes()).hexdigest()==hashlib.sha256(p16.read_bytes()).hexdigest()
(temp/'refined16.blend').replace(p16)
print('FINAL',hashlib.sha256(p16.read_bytes()).hexdigest(),flush=True)
