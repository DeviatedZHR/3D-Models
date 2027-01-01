import zipfile,hashlib,json,shutil,sys,os
from pathlib import Path
from portable import names
p=Path(__file__).resolve().parent;r=p.parents[1];dest=r/names[7]
src={}
for k in names[:7]:src[k]=r/k
src['portable.py']=p/'portable.py'
lst='survey.json mesh.json rec.json fit.json lod.json independent.json source.json round.json weights.json clips.json yaxis.json shapes.json framecheck.json anchorB.json helpers.json'.split()
lst+='sample.py template.py fit.py build.py transfer.py jaw.py bake.py export.py lod.py gpu.py importqa.py verify.py relink.py clipsqa.py render.py stills.py express.py framecheck.py film.py cards.ps1 review.py sourceaudit.py package.py KeystoneFace.hlsl KeystoneClips.cs'.split()
lst+='extra/independent.zip extra/test_input.zip extra/runtime.zip extra/release.py extra/final_B.json extra/final_C.json'.split()
lst+=['fix/'+s for s in json.loads((p/'fix/bundle.json').read_text())['files']]
lst+=['ref/'+f.name for f in (p/'ref').iterdir()if f.suffix in ['.json','.py','.txt']and f.name not in ['save_private.py'] or f.name=='FaceSDF.png']
for i in lst:src['_work/v40/'+i]=p/i
readme="""基石少女 V40　｜　个人学习研究归档

直接打开根目录的两份正式 .blend 即可使用。01 场景为正式制作母版，角色保留原绑定和贴图。运行版的 Keystone 为导出用单骨架，默认折叠显示，F1 为 A 姿态，F701–1276 为主片。F1301–1397 为独立转步的父级跟随测试。按原始作者和相关权利人的限制，全部文件限本地个人学习研究，不发布、不商用、不训练模型。PMX 作者宁嗲我叫那路多。原说明、HOLD、Bandai Namco Research、CMU 授权和来源保存在 Unity 导出包 Keystone/Credits 及 Textures/FaceSDF-Credit.txt。

复核顺序
1　将根目录全部文件解压到短路径。游戏化改造验收 HTML 与 MP4 保持同目录。浏览器可直接打开 HTML。单独只看 HTML 时实渲图仍然可用。
2　Unity 导出包是独立 ZIP，带 Full.fbx、Keystone.fbx、Keystone_LOD1.fbx 和八个单独骨骼片段，原始贴图和面部示例，以及曲线与映射。导出包不包含座椅和摄影棚。Unity Editor 及目标机性能尚未测试。Legacy 的 Y 轴读回数据仅供问题复盘，正式 FBX 全部为 X/−Y 骨轴。
3　SHA256.txt 覆盖本包其余全部文件。Python 3.12 可在根目录运行 python portable.py check。离线几何复核需要 Windows 上的 Blender 5.3.1，BLENDER_EXE 指向 blender.exe，或确保 blender 位于 PATH。执行 python portable.py reimport 将解压同包交付的 FBX，并在新的 scratch 子目录内导入、复核 576 帧和输出对照图。请在新的解压副本中运行，不覆盖任何既有结果。图像 GPU 脚本优先使用 CUDA。
4　如需从正式制作母版重新拟合，选另一份全新解压副本，安装 Python 3.12、NumPy、SciPy，运行 python portable.py rebuild。使用的是已包含 831 个压力模式的 V40 正式母版，直接采样修正后的表面，不再次叠加历史增量。重算基向量允许符号、少量浮点误差或顺序差异，重建结果需再次验证，不追求二进制相同。内含原始生成脚本，portable.py 在 scratch 内切换其输入，避免依赖旧目录。使用约 8 GB 临时空间，图像视频校验另需 OpenCV。可直接用正式成品，无须先运行脚本。

依赖划分
内含所有 7 个正式交付件、2 个贴图归档入口、测量结果、导出及再导入脚本、参考节点与骨架清单、局部衣压缓存、HOLD 录制和坐下/左转测试输入。extra 下三份 ZIP 均为诊断附包，只在单独目录展开使用，runtime.zip 包含额外动作矩阵与衣片重算输入。运行版无需载入任何测试压缩包。
只在复盘制作过程时需要的外部来源包括原始 V39.6 E、V39.5 D、3 份只读 References，以及最初动作和视频。各阶段原始脚本保留其历史输入路径，特别是 fix/rebuild.py 从 E 开始的历史校核、sourceaudit.py、参考图重渲与测试包内的高模复盘，均不属于根目录从 V40 开始的独立入口。此处不重复分发历史 .blend 和整套参考模型。主版本无需旧版 _work、旧 .blend 或网络。视频 A 列沿用当时实渲，成片嵌入本包，不保存全部逐帧原图序列。
"""
src['开始阅读.txt']=readme.replace('、2 个贴图归档入口','').encode('utf8')
sums=[]
with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True)as z:
 for n,f in src.items():
  b=f if isinstance(f,bytes)else f.read_bytes()
  sums.append(hashlib.sha256(b).hexdigest()+'  '+n)
  z.writestr(n,b,compress_type=zipfile.ZIP_STORED if n.endswith(('.zip','.mp4','.blend'))else zipfile.ZIP_DEFLATED)
 z.writestr('SHA256.txt','\n'.join(sums))
print(len(sums),dest.stat().st_size,flush=True)
q=p/'release'
q.mkdir(exist_ok=True)
with zipfile.ZipFile(dest)as z:
 assert z.testzip()==None
 z.extractall(q)
print('crc OK',flush=True)

