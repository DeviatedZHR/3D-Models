"""For private non-commercial study in authorized worktree only. No public reuse."""
from pathlib import Path
import bpy,sys,json,hashlib
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src
name='T_actor_common_female_face_01_SDF.png.001'
with bpy.data.libraries.load(str(src['F']),link=False)as(a,b):b.images=[name]
im=b.images[0];raw=im.packed_file.data
assert raw[:8]==bytes.fromhex('89504e470d0a1a0a')
sha=hashlib.sha256(raw).hexdigest()
assert sha==json.loads((p/'F.json').read_text('utf8'))['img'][name][4]
(p/'FaceSDF.png').write_bytes(raw)
(p/'FaceSDF-Credit.txt').write_text(f'FaceSDF.png  |  {sha}\n仅限本地个人非商业研究，不公开再分发。保留原权利人与参考模型署名。\n来源：References/Endministrator-F.blend，女管理员参考工程内置 {name}，原作《明日方舟：终末地》鹰角网络及相关权利人。原工程路径中可见 cy174_d1000cfb88fe6b40645e70a2de2d13ce、令吾05、新杨XIYAG、MiZiZZz 等署名线索，无法据此确认该单张图的独立制作者与许可。\n1024×1024，原始 PNG 字节，Non-Color，R/G 均值。sRGB 关闭，避免有损通道预处理。无需导入此图才能查看 V39.6。\n','utf8')
print('ok',len(raw),sha)
