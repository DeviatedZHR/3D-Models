from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from base5311 import *
bpy.ops.wm.open_mainfile(filepath=str(p11),load_ui=True)
print('Loaded',C.scene.name,len(B.scenes),'linked',len(B.libraries),'missing',[(i.name,i.filepath)for i in B.images if i.source=='FILE' and not i.packed_file and i.users])
assert len(B.scenes)==8 and not len(B.libraries)
for s in B.scenes:
 tag=s['trial'];key=tag[-2:]
 activate(s,160);d=C.evaluated_depsgraph_get()
 o=ids(s)
 p,t=geom(o['0972'],d)
 if tag.startswith('GY'):
  ref=np.load(U11/(key+'.npy'),mmap_mode='r')[160,len(k.v):len(k.v)+len(k.q)]
  assert p.shape==ref.shape
  print(tag,p.shape,np.linalg.norm(ref-p,axis=1).max(),s.frame_end,flush=True)
 else:print(tag,len(o),len(p),s.frame_end,flush=True)
print('done')
