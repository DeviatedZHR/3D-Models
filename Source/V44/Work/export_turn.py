# Blender 5.3.1. Directly read the separate take; no reuse of Full corrections.
from pathlib import Path
import numpy as np, bpy, json,sys
W=Path(__file__).resolve().parent
p=W.parent
src=next((p.parent/'V43').glob('*游戏运行版.blend'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
m=json.loads((p/'Site/assets/model.json').read_bytes())
r=s.objects['Keystone']
names=[b['name']for b in m['rig']]
bind=np.array([np.asarray(r.matrix_world@r.data.bones[n].matrix_local) for n in names])
inv=np.linalg.inv(bind)
blocks={o.name+'_'+b.name:b for o in s.objects if o.type=='MESH' and o.data.shape_keys for b in list(o.data.shape_keys.key_blocks)[1:]}
fit=[blocks[n] for n in m['fitNames']]
face={n:k for n,k in blocks.items() if n not in m['fitNames']}
def snap(f):
 s.frame_set(f);arm=r.evaluated_get(bpy.context.evaluated_depsgraph_get())
 world=np.asarray(arm.matrix_world)@np.array([np.asarray(arm.pose.bones[b].matrix)for b in names])
 return world@inv,[k.value for k in fit],[k.value for k in face.values()]
M,K,F=zip(*(snap(f) for f in [719,750,844,893,1058,1065,1192,*range(1277,1398)]))
print('keys',len(blocks),len(fit),len(face),list(face),np.min(K[7:]),np.max(K[7:]),'root',M[7][0],M[-1][0],flush=True)
np.savez(W/'Scratch/turn.npz',M=M,K=K,F=F,fn=list(face),bind=bind)

