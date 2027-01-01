import zipfile,numpy as np,json,shutil,hashlib,sys,os,subprocess,scipy,shapely
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=D/'Temp/portable';P=S/'V53.4';R=S/'V53.3'
for f in [P/'Tools',P/'Temp',P/'Audit',P/'Checks',R/'ProbeX',R/'Temp']:f.mkdir(exist_ok=True,parents=True)
for n in 'assemble shell fair quality trunk contour palms hips legs_reflow legs toes validate_o3d'.split():
 file=D/'Tools'/(n+'.py')
 shutil.copyfile(file,P/'Tools'/file.name)
s=np.load(D.parent/'V53.3/Temp/S1.npz')
v=s['v'][0];mask=(v[:,0]>0)&(v[:,2]<165)&(s['ids'][s['part']]=='0972')
f=s['f'];f=f[mask[f].all(1)]
ids=np.unique(f)
np.savez_compressed(R/'Temp/S1.npz',v=v[ids][None],f=np.searchsorted(ids,f),ids=np.array(['0972']),part=np.zeros(len(ids),int))
shutil.copyfile(D.parent/'V53.3/ProbeX/raw.npz',R/'ProbeX/raw.npz')
for file in (D/'Audit').glob('*.json'):shutil.copyfile(file,P/'Checks'/file.name)
for n in ['assemble','validate_o3d']:
 subprocess.run([sys.executable,'-B','-X','utf8',str(P/'Tools'/(n+'.py'))],cwd=P,check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
o=np.load(D/'Temp/result.npz');h=np.load(P/'Temp/result.npz')
for k in o.files:assert np.array_equal(h[k],o[k]),k
shutil.copyfile(D/'Temp/result.npz',P/'Temp/result.npz')
assert hashlib.sha256((P/'Temp/result.npz').read_bytes()).hexdigest()==json.loads((P/'Checks/open3d.json').read_text('utf8'))['result_sha256']
(S/'说明.md').write_text(f"""# V53.4 小刻 X1 原壳补全

这里存放本版的几何数据、重建程序及校验结果。可编辑场景和离线查看页另行提供。

- 本版使用 X1 对齐后的原始皮肤网格。原始 7,301 个三角面仍按原顺序位于网格前段。合并同坐标拆点时保留原有的逐面角 UV，原有面角点坐标完全相同。
- 补全躯干时以边界和周边曲率引导，补足双肩、上背小片周围、肋缘及腰部。腰部转接到左右大腿。腕口与每根指段之间单独搭建掌指和指蹼。缺失侧膝、小腿参考对侧，足部根据 S1 鞋楦推定足弓、踝与分趾。现存绑带压力痕和部分折面保留。
- 工作网格只留颈顶的 20 边环。三角网格的接缝连续性以共边、夹角和各视角外观检查。没有进行绑定、动作检验、服装适配或补面 UV 展开。场景 04 的临时闭合副本没有计入主网格。
- V53.4/Temp/result.npz 存储最终数组。p 为毫米制坐标，f 为从 0 开始的三角面编号，tag 取值 0 至 4 依次表示原壳、肩与躯干、腰髋、掌指、腿足。src 在源顶点处保存一个对应原编号，新增点取 −1。vid 将旧版顶点映射到合并网格，raw 是旧版顶点的源索引，neck 是颈口索引。
- V53.4/Checks 保存交付时的三份记录，分别为几何分区、Open3D 独立检查、Blender 重新打开后的原件比对。接缝夹角按中位数、第 95 百分位、最大值排列，单位为度。
- V53.3 目录仅含试套皮肤数组和 S1 足部截取数据。请保留解压后的目录关系。重跑时只更新解压目录内 V53.4/Temp 与 V53.4/Audit。完整 Blender 试套工程未包含在此包中。
- 复算环境使用 Python {sys.version.split()[0]}、NumPy {np.__version__}、SciPy {scipy.__version__}、Shapely {shapely.__version__} 和 Open3D 0.19.0。已在独立目录重跑，重建后各数组均逐值相等。

仅做核验时运行第二条命令。完整重建时从解压根目录依次执行以下命令。

```
python -B -X utf8 V53.4/Tools/assemble.py
python -B -X utf8 V53.4/Tools/validate_o3d.py
```
""",encoding='utf8')
dst=D/'Delivery/基石少女-V53.4-补面数据与校验.zip'
with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_DEFLATED)as z:
 for file in sorted(S.rglob('*')):
  if file.is_file() and file.parent.name!='Audit':z.write(file,file.relative_to(S).as_posix())
 z.writestr('V53.4/Audit/','')
with zipfile.ZipFile(dst)as z:assert z.testzip()is None
print('PASS REPRO',dst.stat().st_size)
