from kit535 import *
import hashlib,zipfile
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
D=R/'Delivery'
master=next((R/'Blender').glob('*.blend'))
ss=next((H/'Blender').glob('V53.3-*.blend'))
files=[master,ss,X/'Temp/result.npz',H/'Temp/S1.npz',*(D.glob('*.html')),*(D.glob('*.png'))]
rr=json.loads((A/'verified535.json').read_text('utf8'))
assert digest(master)==rr['sha256'] and not rr['T1']['hits']
assert sum(x>0 for x in json.loads((A/'surface.json').read_text('utf8'))['T1']['Dress'].values())==0
meta={'release':'V53.5-T1','status':'review / V54 on hold','scene':[('01','T1'),('02','S1'),('03','V53.4 raw'),('04','T1 gray')],'files':{str(p.relative_to(R.parent)):digest(p)for p in files},'skin':'0972','shorts':'0973','armature':'S1','source_triangles':23984,'motion':[1,170],'relaxed':171,'a_pose':0,'review_assets':966,'mcp':['gray535.glb','try535.glb','up535.glb']}
inputs='body.npy bones.npz offset.npy rem.npy rig.npz shortbind.npz shorts.npz socks.npy gray535.glb try535.glb up535.glb'.split()
meta['prepared_inputs']={n:digest(U/n)for n in inputs}
(R/'Mapping/handoff.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
(R/'Mapping/说明.md').write_text("""# V53.5 · T1 复核与接续

主文件为单独交付的《基石少女-V53.5-人体与适衣.blend》。本包用于保留审阅证据、绑定输入、制作脚本与三个简化预览，解压过程无需覆盖项目源文件。未进入 V54。

## 预览与播放

- 主工程保存于 F171。场景 01 为 T1，02 为 S1，03 为补全原壳，04 复用新人体的网格和骨架并保留双足。F000 为 A 字，F001–170 为连续测试。切换场景后对齐时间轴。
- 只需查看时，可在空场景独立导入 Temp 的任意一份 GLB。try535 为自然垂臂，up535 为双臂上举，均为左 S1 右 T1。gray535 从左到右为 S1、V53.4、T1。GLB 为静态简化色，未包括独立压线与描边，正式材质以主工程为准。
- 离线网页的穿衣静帧采用 Cycles，灰模与逐帧序列按同帧顶点和固定三角划分绘制。V53.4 在动作页借用 T1 权重，保留原壳差量。V53.4 本身没有头部、服装与动作。

## 检查口径

- verified535.json 为复开最终工程后的 Blender 实际三角面检查，包含原保存状态及临时启用旧节点的复测。日常使用保持保存状态。关闭鞋内隐藏可看到脚背与鞋面相交。该可逆遮罩没有切除母体网格。
- surface.json 另列 172 帧衣片自身相交对数，排除共顶点三角。起身 F163、抬臂 F030 和迈步 F138 有残留。局部重叠对数不等于可见穿模处数。
- thigh.json、cross.json 记录大腿修整与径向抽样，方向由 −180° 起每 5°，高度 Z652 至 Z866 每 2 mm 采样。shorts.json 与 shortbind535.json 记录裁片来源和权重。X1 原面保留其 UV，补面和安全裤没有进行 V54 的正式展 UV 与通道绘制。
- 审阅版为骨架、几何节点与形态键驱动。测试不代替物理求解、任意新动作和全部装饰的碰撞检验。

## 本地接续

Tools 中的脚本依赖原项目平级目录 V53.3、V53.4 与其上游依赖，不能只靠本包独立再生成角色。主工程可独立打开。若仅需复核，可在独立目录新建 Blender 文件夹，放入唯一的主工程，然后用 Blender 5.3.1 后台运行 Tools/verify535.py。复核会在该目录 Audit 内重写同名复核表，需留存原始记录时请用副本。

手工重建使用原项目树与预备好的 Temp 输入。在项目副本运行 master535.py，随后 export535.py -- final、surface535.py、verify535.py、views535.py。普通 Python 运行 visual535.py 和 visual535.py film，再运行 refresh535.py、mcp535.py、review535.py。重建会写入同名文件。改动前请保留本次审阅工程和 handoff.json 指纹。
""",'utf8')
pack=D/'基石少女-V53.5-复核与预览包.zip'
tools='base535 bones535 build535 contact535 export535 fit535 hit535 kit535 master535 mcp535 refresh535 review535 rig535 rigcheck535 shortbind535 shortcheck535 shorts535 socks535 studio535 surface535 thigh535 verify535 views535 visual535 handoff535'.split()
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in [*A.glob('*.json'),*(R/'Mapping').glob('*'),*[U/n for n in inputs],*[R/'Tools'/(n+'.py') for n in tools],R/'Tools/panel535.html',R/'Tools/checkpage.ps1']:
  z.write(p,str(p.relative_to(R)))
with zipfile.ZipFile(pack)as z:
 assert z.testzip() is None
 print(len(z.namelist()),pack.stat().st_size)

