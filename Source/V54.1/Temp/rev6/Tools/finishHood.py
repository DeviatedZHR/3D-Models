from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import ring541,hood541,cloth541hood
saved=next((ROOT541/'Temp/rev5').glob('*.blend'))
assert hashlib.sha256(saved.read_bytes()).hexdigest()=='9dea762cdac9d8588552be0c2bed675c9ef0c7486e855af3505dafb4c861c800'
s,o=load541('B1',saved)
b16.activate(s,171);hood541.apply(s,o);C.view_layer.update()
cloth541hood.apply(s,o);C.view_layer.update()
ring541.apply(s,o);C.view_layer.update()
B.texts['00 · V54.1 使用说明'].write('\n本次增补　0943 在 0937 帽根与 0940 后身之间延续原缝，保留露肩与后帽折叠。0845、0846、0847 指环三件按中指近节剖面一起调整。')
assert len(B.scenes)==2 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
C.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('B1',hashlib.sha256(out.read_bytes()).hexdigest(),out.stat().st_size,flush=True)
