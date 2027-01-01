from pathlib import Path
import zipfile,hashlib,json,struct
R=Path(__file__).resolve().parents[1]
out=R/'Delivery/基石少女-V53.11-剖面数据与MCP预览.zip'
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
root=R.parent/'Blender/基石少女-V53.11-坐姿与肩口.blend'
assert digest(root)=='61fce94f410c9fdeb44f131879e3e403c48a77d03b3a6f4edca583362a7f839f'
master=next((R/'Blender').glob('*.blend'))
audit=R/'Audit'
cfg=json.loads((audit/'Y5sub.json').read_text('utf8'))
assert len(cfg['rows'])==389 and not cfg['issues']
files=[audit/(k+'.json')for k in ['quality','Y3sections','Y4sections','Y5sections','Dsections','Xsections','Y4','Y5','Y5sub']]
for path in sorted((R/'Mapping').glob('fold*.glb')):
 b=path.read_bytes()
 assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
 desc=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
 assert len(desc['nodes'])==(3 if path.stem=='foldall'else 2)
 assert all(n['rotation'][1]<0 for n in desc['nodes'])
 files.append(path)
assert len(files)==16
for n in 'master.py foldbase.py hip.py hip.npz rear.py restback.py tension.py tension.npy mid.npy feather.py binding.py sample.py section.py measure.py compareglb.py quality.py inbetween.py live.py'.split():files.append(R/'Tools'/n)
readme="""基石少女    V53.11    /    髋前贴合追加试版

可独立查看的文件

Mapping 目录包含 7 份 Blender 可导入的静态 glTF 快照，无需原工程即可查看。可编辑的动画场景见另附的 .blend。快照为几何核验使用简化配色。以下顺序对应 MCP 场景编号。

11  foldall        坐姿斜前，依次 Y3、Y4、Y5
12  foldbody       髋前灰模，Y3 与 Y4。Y5 人体和安全裤与 Y4 相同
13  foldmid        F154 过渡，Y3 与 Y5
14  foldrear       坐姿斜后，Y3 与 Y5
15  foldside       坐姿侧视，Y3 与 Y5
16  foldback       站姿斜后，Y3 与 Y5
17  foldstand      站姿侧视，Y3 与 Y5

Audit 目录

quality.json 记录各自 F000 上定义的纵横材料线。mm 按路径、帧次排列。mean 为总长之比。low 和 high 为同帧单线比值范围。edge 依次为网格边长比的第 50、95、99 百分位与峰值。
各版 sections.json 包含 F144 至 F170 的矢状切线，F160 加密为 10 纵 10 横。坐标为相对于各自双髋中点的毫米值。纵剖按 Y、Z 排列，横剖按 X、Y 排列。D 为女管理员，X 为小刻。
Y5sub.json 是最终 .blend 的整帧与子帧抽检。0610 和 0727 数组为同外衣、相邻底座、羽片的连接面交对数，需要留有接合。其他接触检查对象见 inbetween.py。检查不能覆盖任意动作。
Y4.json 与 Y5.json 的 body_diff 是相对原始 Y3 在变形后空间中的最大顶点距离。整体姿势相同，局部形态由髋角驱动。

本地工程配套文件

Tools 目录保留本轮实际使用的形态参数和集成、采样、校核脚本。它们依赖 D 盘历史项目基线与 Python 环境。仅在原工程 FoldStudy 目录的副本中重建，使用 master.py 时会在副本中生成同名项目。仅查看效果时直接打开另附的 .blend 或导入 GLB，无需运行脚本。"""
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 z.writestr('使用说明.txt',readme.encode('utf-8-sig'))
 z.writestr('manifest.json',json.dumps({'source_Y3':digest(root),'master':digest(master),'sha256':{str(f.relative_to(R).as_posix()):digest(f)for f in files}},ensure_ascii=False,indent=2))
 for f in files:z.write(f,f.relative_to(R).as_posix())
with zipfile.ZipFile(out)as z:
 assert not z.testzip()
 print(len(z.namelist()),out.stat().st_size)

