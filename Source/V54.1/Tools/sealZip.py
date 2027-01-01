import zipfile,json,hashlib,sys
from pathlib import Path
M=Path(__file__).resolve().parents[1]
A=M.parent/'基石少女-V54.1-定档';S=M/'Temp/sealed';b=next(A.glob('*.blend'));old=next((M/'Blender').glob('*.blend'));ref=json.loads((S/'pre/isolated.json').read_text('utf8'))
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert ref['archive_portability_pass'] and h(b)==ref['sha256'] and h(old).startswith('970a598f')
zz=A/'基石少女-V54.1-双工程存档.zip'
items={b.name:b,'原版对照/'+old.name:old,'独立验证/ridgeIsolated.py':M/'Tools/ridgeIsolated.py','独立验证/出档指纹.json':S/'pre/isolated.json','独立验证/F037.png':S/'pre/F037.png'}
with zipfile.ZipFile(zz,'w') as z:
 for k,f in items.items():z.write(f,k)
 z.writestr('SHA256SUMS.txt',''.join(h(f)+'  '+k+'\n'for k,f in items.items()))
 z.writestr('说明.txt',"""基石少女   |   V54.1   |   Blender 5.3.1
解压后打开根目录的定档工程，选择 B1 场景。时间轴 0–171，F037 举臂，F085 挥手，F130 交臂，F160 坐姿。图像已打包，运行已有动作无需安装旧工程脚本。原版对照目录存放修前 970a598f 文件。两份工程均含旧 A1 对照场景。
此包保留实际工程、原版和在空环境核对几何与图片的独立脚本。旧动作集、参考角色和整套历史制作工具仍按工作区保留。若替换动作，需重新计算衣裙响应、肩领接触并复测。请在副本上继续编辑。
验证命令可用 blender -b --factory-startup --disable-autoexec --offline-mode -t 2 --python-exit-code 1 -P 独立验证/ridgeIsolated.py -- 基石少女-V54.1-B1-定档.blend 回读结果 独立验证/出档指纹.json
""")
with zipfile.ZipFile(zz) as z:
 assert z.testzip() is None
 for k,f in items.items():assert hashlib.sha256(z.read(k)).hexdigest()==h(f)
 z.extract(b.name,S/'isolated')
print(h(zz),h(b),zz.stat().st_size)