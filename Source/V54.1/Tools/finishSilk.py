from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import fitSheen,fitWeave
saved=next((ROOT541/'Temp/rev7').glob('*.blend'))
assert hashlib.sha256(saved.read_bytes()).hexdigest()=='3c665ed7e23fa72e79b96a0a2b00c170cace97d4d8394be0206df388f5a7d662'
assert hashlib.sha256(out.read_bytes()).hexdigest()==hashlib.sha256(saved.read_bytes()).hexdigest()
s,o=load541('B1',saved)
b16.activate(s,171)
def snapshot():
 dg=C.evaluated_depsgraph_get()
 return [arr.copy() for k in ['0937','0940','0943','0972','Dress']for arr in b16.geom(o[k],dg)]
old=snapshot()
fitWeave.apply(s,o);fitSheen.apply(s,o);C.view_layer.update()
assert all(np.array_equal(a,b)for a,b in zip(old,snapshot()))
B.texts['00 · V54.1 使用说明'].write('\n材料复查　侧胸 51 个面角重新校准纱距，翻领明暗带随新轮廓分布，未移动 UV 岛。')
assert len(B.scenes)==2 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
C.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('B1',hashlib.sha256(out.read_bytes()).hexdigest(),out.stat().st_size,flush=True)
