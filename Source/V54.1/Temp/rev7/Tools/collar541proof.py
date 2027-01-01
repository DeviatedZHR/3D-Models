from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
here541=Path(__file__).resolve().parents[1];temp541=here541/'Temp'
sys.path.insert(0,str(here541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(here541/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((here541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='A1')
b16.activate(s,171)
o=b16.ids(s)
dg=bpy.context.evaluated_depsgraph_get()

import collar541
collar541.apply(s,o)
out=np.load(temp541/'collarPeaks.npy')[4]
obs=['0972','Facing','0940','Dress','0943']
data={}
for j in dict.fromkeys([171,37,130,16,145,150,160,*range(172)]):
 s.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 v,f=b16.geom(o['0937'],dg);tr=b16.tree(v,f)
 err=float(np.max(np.abs(out[j]-v)));t=[len(b16.selfcheck(tr,f)),*[len(b16.hits(tr,b16.tree(*b16.geom(o[k],dg))))for k in obs]]
 data[j]=[err,t]
 if sum(t[:-1])or err>.005 or j in [171,37,130,160,150]:print('sample',j,err,t,flush=True)
(here541/'Audit/collarProof.json').write_text(json.dumps(data),'utf8')
