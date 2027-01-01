from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import fitNeck,fitNeckG,chestFit
saved=next((ROOT541/'Temp/rev6').glob('*.blend'))
assert hashlib.sha256(saved.read_bytes()).hexdigest()=='6d1626b7587519d3e9725fe462aec32d36b06641fb5efa66d8ba9dfd1b25fc41'
assert hashlib.sha256(out.read_bytes()).hexdigest()==hashlib.sha256(saved.read_bytes()).hexdigest()
s,o=load541('B1',saved)
b16.activate(s,171)
chestFit.apply(s,o,'chestE')
fitNeck.apply(s,o);fitNeckG.apply(s,o)
C.view_layer.update()
B.texts['00 · V54.1 使用说明'].write('\n领口和侧胸精修　0937 原翻领整带沿肩收回，重新排布高光。0940 外衣前片用两侧袖窿压缩量与衣层锚点调整侧胸，原有袖根样式和体表保留。')
assert len(B.scenes)==2 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
C.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('B1',hashlib.sha256(out.read_bytes()).hexdigest(),out.stat().st_size,flush=True)
