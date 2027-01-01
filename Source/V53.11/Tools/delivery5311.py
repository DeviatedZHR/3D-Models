from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
root=Path(__file__).resolve().parents[1]
dest=root/'Delivery'/'基石少女-V53.11-MCP与校核.zip'
intro="""基石少女 V53.11　坐姿、髋膝与肩口

先看单独交付的四版交互验收 HTML。可离线打开，点击图片可放大。连续动作页可以在女管理员、Y0、Y3、小刻和四个 Y 版之间切换。纵横剖面可选主版本和对照。
Blender 母版单独交付。00–03 为 Y0 至 Y3 穿衣场景，10–13 为对应人体灰模。F150 半蹲、F160 坐姿、F163 起身、F037 举臂、F171 站姿。场景帧号相互独立。

Mapping 内 10 个 GLB 为静态预览，简化了材质。可直接导入 Blender。文件名 sit5311 为坐姿侧视、seat5311 为坐姿正面、up5311 为抬臂、bend5311 为半蹲。双人并排时左 Y0 右 Y3，四人从左到右为 Y0、Y1、Y2、Y3。要整组加载，在解压后的新 Blender 会话通过脚本编辑器打开并运行 Tools/live5311.py。脚本保留已存在的同名场景。

Y0 原样保留 V53.10-X1。Y1 增加按双侧关节角驱动的髋膝和安全裤形态键。Y2 增加前摆、侧褶及后幅分区和承托约束，针对左右不同褶深分配余量。Y3 增加贴身的肩口内贴边。原翻领和设计露肩保留。
本轮依据现有工程动作和两套参考模型自身绑定。没有游戏原生全身动作。座面以项目 F160 的 515 mm 为校准高度，由双髋姿态和衣片位置驱动。未验证任意座椅、任意新动作或帧间全部姿态。

主要证据
Audit/final5311.json 含母版与对照校验值、F160 白裙超过两倍的边及各帧数量。编号按工程组合顶点，初始长度大于 1 mm。极值仍约 3.02 倍。侧褶三条新增超限边均已降回 2 倍以内。白裙最低点离座面约 0.54 mm。
Audit/Y0.json 至 Y3.json 为各组 172 帧的 31 项自交及部件对检查。肩口额外八项在 shoulderTest.json。范围限指定部件和离散帧。
Audit/shape5311.json 记录髋部、大腿、前摆和膝窝。F160 X=76.3 mm、髋心上 33.5 mm 的后缘按同层对比。女管理员 D1 是外套，D88 是近身层，小刻 X16 是短裤所在的近身层。髋根取 X=45 mm、髋前 74 至 34 mm 的下缘高差。膝后采用角平分线 60 mm 处的横向间隙，负值为重叠。小刻部分衣下网格缺失。
Audit/body5311.json、bodyArea.json 及 bodyPosterior.json 是 Y1 人体独立复核。Y2、Y3 沿用同一形变。局部皮肤接近后，膝后单面压缩增加。安全裤局部峰值边长比从 1.460 增至 1.466。
Audit/shoulderVisibilityFull.json 含 172 帧 × 120 方向 × 911 个受保护采样点的分角度汇总。比较同一 Y3 贴边关闭和开启，仅对朝外点测量，未模拟透明贴图。没有覆盖任意连续角度。
Audit/tracks5311.json 是 23 个解剖关节的逐帧位置距离。matched5311.json 是小刻同源边变化，regions5311.json 比较近关节边的变形。D、X 的服装与遮挡范围不同，数值不可等同。
Audit/cuts5311.json 为交互页剖面数据，四组各 11 个姿态、20 纵剖和 27 横剖。计量单位为 mm。坐姿髋部纵剖还可查看交互页的形变校核。
Tools 保存本轮增量制作与复核代码，除静态预览加载外，重建依赖原 D 盘工程的历版模型、工具和缓存。打开母版、HTML 或 GLB 不依赖这些缓存。没有进入 V54。
"""
files=[p for p in (root/'Tools').glob('*') if p.is_file()and p.name not in ['testpage.ps1','skirtAudit.py','skirtC.py','skirt24.py']]
files.extend(p for p in (root/'Audit').glob('*.json')if p.name not in ['skirtChecks.json','shoulderVisibility.json'])
files+=list((root/'Mapping').glob('*.glb'))
files+=[root/'Temp'/n for n in ['bodyTest.py','bodyJ.py','bodyInfo.py','bodyMeasure.py']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert len([p for p in files if p.suffix=='.glb'])==10
manifest={str(p.relative_to(root)):sha(p) for p in files+[next((root/'Blender').glob('*.blend')),*list((root/'Delivery').glob('*.html')),*list((root/'Delivery').glob('*.png'))]}
with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
 z.writestr('V53.11-使用与校核说明.txt',intro.encode('utf-8-sig'))
 z.writestr('SHA256.json',json.dumps(manifest,ensure_ascii=False,indent=1))
 for p in files:z.write(p,p.relative_to(root))
with ZipFile(dest)as z:assert z.testzip() is None
print(dest,dest.stat().st_size,len(files))
