from pathlib import Path
import json,hashlib,zipfile,sys
R=Path(__file__).resolve().parents[1];A=R/'Audit';T=R/'Temp';D=R/'Delivery'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
U=json.loads((A/'readback541.json').read_text('utf8'))
assert U['b1']==sha(next((R/'Blender').glob('*.blend'))) and U['samples']==1369
def pack(dst,files,notes=None):
 with zipfile.ZipFile(D/dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as out:
  for f in files:
   assert f.is_file() and f.stat().st_size>0,f
   out.write(f,f.relative_to(R).as_posix() if notes else f.name)
  if notes:
   out.writestr('说明.txt',notes)
   out.writestr('SHA256.json',json.dumps({'project':U['b1'],'base':U['a1'],'files':{x.relative_to(R).as_posix():sha(x)for x in files}},ensure_ascii=False,indent=2))
 with zipfile.ZipFile(D/dst) as f:
  assert not f.testzip()
  print(dst,len(f.namelist()),(D/dst).stat().st_size)
files=sorted(D.glob('0*.png'));assert len(files)==8
pack('基石少女-V54.1-八张手机对照图.zip',files)
keys="""fitNeck cloth541fitreview cloth541fitlock match541 side541 A1 B1 B1sub0 B1sub1 B1sub2 B1sub3 readback541 lock541 vis541 pixel541 reference541 pan541 cloth541atlas hood cloth541hood cloth541cuff cloth541cuffframes cloth541density cloth541final cloth541footprint cloth541manifest cloth541static cloth541rollframes cloth541phase cloth541grain collarWidths collarGuard collarSealing collarAnim cuffFormal yoke541formal yoke541formalArc yoke541formalstats yoke541formalUpper""".split()
sources=[A/(key+'.json')for key in keys]+[T/(key+'.json')for key in ['hoodVision_9dea','hoodVision_970a','ring541formal','thigh541formal','thigh541angles','id541profiles_6d16','id541profiles_970a','id541profiles_first','id541profiles_A1']]
sources += [T/(key+'.log')for key in ['buildN','patchN','extraN','picsN','filmN0','filmN1','filmN2','panN','occN','evalN','glN','showN']]
sources+=sorted((R/'Textures/Cloth').glob('*.png'))
sources+=[R/'复核说明.md']+sorted((R/'Tools').glob('*.npz'))+sorted((R/'Tools').glob('foot*.npy'))
for pat in ['clothHoodDye.npz','clothUV_*.npz','clothFlow_*.npz','clothCuff_*.npz']:sources+=sorted(T.glob(pat))
sources+=[R/'Tools'/(n+'.py') for n in 'finishFit finishSilk fitWeave fitSheen fitNeck chestFit chestE chestGeo chestLocus sidePlate fitView finishHood patchView hoodVision hood541 cloth541hood ring541 base541 buildTail finishTail yoke541 cloth541bake flow541 seam541 roll541 roll541guard fair541 cloth541 cloth541grainfit cloth541roll cuff541 cloth541cuff finishMetal thigh541 warp541 limit541 evalTail sub541 occ541 lock541 verify541 compare541 renders541 extra541 pan541 signal541 pixel541 id541variant id541profiles'.split()]
notes="""基石少女 V54.1 B1　实测与织物图集
正式工程独立交付，Blender 文件已包含所用贴图，正常打开无需解压本包。
Audit/readback541.json 为本次回读摘要，B1sub0–3 按帧号交错记录 1,369 个时刻。vis541 是成衣保护点遮挡测试。lock541 保留原始逐坐标严格相等项，按要求改动右大腿、两袖及翻领后，整体严格相等为假。腰衬与下摆线长的数值差见复核说明。
9dea 是后帽与指环修正前的 B1，6d16 是领口与侧胸修正前的 B1，3c66 为织纹复校前的试算，970a 是本次交付。戒指与帽根的修正以 9dea 为对照，参考角色采用同骨流重定向。id541profiles_first 是初次翻领样本，A1 为基准，970a 为正式候选。cloth541static 的前后对比基于本版几何。贴图为 Indigo 深蓝人字纹、Pearl 月白缎纹，NormalGL / Tailor / Yarn 分别为法线、裁片参数、纱线纹理。
Tools 与 Temp 归档使用的关键程序和参数，供工程复查，依赖本机历代项目、原始 A1、过渡工程和 Blender 环境，非独立安装包。"""
pack('基石少女-V54.1-贴图与实测记录.zip',sources,notes)
