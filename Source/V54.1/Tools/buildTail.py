from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import shutil,tempfile
import fair541 as seatStars,roll541,roll541guard,cloth541,cloth541roll,yoke541,cloth541bake,finishMetal,flow541,seam541,cuff541,cloth541cuff,thigh541
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(src)=='634cb31902c344ea63502f41cc1f670e61913542f1947796b091bb557a91cecc'
a,ao=load541('A1');base=a.name
for s in list(B.scenes):
 if s!=a:B.scenes.remove(s)
a.name='00　A1 · 双面料对照'
bpy.ops.outliner.orphans_purge(do_recursive=True)
with tempfile.TemporaryDirectory(dir=ROOT541/'Temp') as folder:
 c=Path(folder)/'baseline.blend';shutil.copyfile(src,c)
 with B.libraries.load(str(c),link=False) as (aa,bb):bb.scenes=[base]
 scene=bb.scenes[0]
scene['trial']='B1';scene.name='01　B1 · 织纹、翻领与星饰'
b16.activate(scene,171);ob=b16.ids(scene)
for module in [yoke541,cloth541bake,flow541,seam541,roll541,roll541guard,seatStars,cloth541,cloth541roll,cuff541,cloth541cuff,finishMetal,thigh541]:
 print('apply',module.__name__,flush=True)
 module.apply(scene,ob);C.view_layer.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
for lib in list(B.libraries):
 assert not list(lib.users_id)
 B.libraries.remove(lib)
for t in list(B.texts):
 if '使用说明'in t.name:B.texts.remove(t)
tx=B.texts.new('00 · V54.1 使用说明')
tx.write('00 为 V54 A1 原色对照。01 为 V54.1 B1。请在同帧切换两场景，使用渲染模式核对。F037 举手，F130 交臂，F150 半蹲，F160 坐稳，F165 起身，F171 站姿。使用工程重定向动作。\nB1 的 12 个裁片采用 KS_Textile541。V54.1 面料强度节点可调；默认相机为正交，根据出图分辨率和正交范围衰减细纹。织纹以外的原 UV 继续用于图案、绘缝和控制。采用原翻领的连续折面整体贴肩，未加连接片。蓝袖从内圈连到外翻袖口，保留手腕出口。袖窿、十字星与右大腿前外侧的局部平滑只作用于 01 场景。')
assert len(B.scenes)==2 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
C.preferences.filepaths.save_version=0
b16.activate(scene,171);bpy.ops.object.select_all(action='DESELECT')
C.view_layer.objects.active=ob['0940']
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('B1',h(out),out.stat().st_size,flush=True)
