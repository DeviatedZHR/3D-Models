from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import warp541,limit541
saved=next((ROOT541/'Temp/rev4').glob('*.blend'))
assert hashlib.sha256(saved.read_bytes()).hexdigest()=='d1c772ced98178e199673be342d21beabdedfbaee7bfc04064c1b9a72aba7de7'
s,o=load541('B1',saved)
b16.activate(s,171);warp541.apply(s,o);limit541.apply(s,o)
B.texts['00 · V54.1 使用说明'].write('\n双袖织纹按 172 帧的边长范围拟合。两侧蓝袖的 KS541_Footprint 控制亚像素采样，不逐帧改动纱线坐标。')
assert len(B.scenes)==2 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
C.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('B1',hashlib.sha256(out.read_bytes()).hexdigest(),out.stat().st_size,flush=True)
