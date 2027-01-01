"""Same geometry/material comparison, Blender 5.3.1. No .blend file is saved."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'Tools'))
from rig import *
import alloy
trial='preview' in args
f=src if trial else dst
load(f)
sc=next(s for s in B.scenes if s['trial']=='RP2')
C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
ob=piece(sc,'Metal')
ob.data=ob.data.copy()
def geometry():
 C.view_layer.update()
 obj=ob.evaluated_get(C.evaluated_depsgraph_get())
 x=np.empty((len(obj.data.vertices),3),'f');obj.data.vertices.foreach_get('co',x.ravel())
 return hashlib.sha256(x.tobytes()).hexdigest()
before=geometry();res=alloy.finish(ob,'RP2-material');assert geometry()==before
print('Geometry confirmed',before,flush=True)
camera(sc,'detail')
sc.cycles.device='CPU';sc.render.filepath=str(D/'Temp'/('alloy-p2'+('-test'if trial else '')+'.webp'))
C.view_layer.update()
assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
dump(Path(sc.render.filepath).with_suffix('.json'),dict(source=sha(f),geometry=before,material=res,image=sha(Path(sc.render.filepath))))
