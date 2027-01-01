from pathlib import Path
import json,hashlib,zipfile
M=Path(__file__).resolve().parents[1];t=M/'Temp';s=t/'sealed';A=M.parent/'基石少女-V54.1-定档'
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
g=json.loads((t/'wireSpace.json').read_text('utf8'))
pre=json.loads((s/'pre/isolated.json').read_text('utf8'));post=json.loads((s/'post/isolated.json').read_text('utf8'))
assert pre['sha256']==post['sha256']==h(next(A.glob('*.blend'))) and all(post['comparison'].values())
grid='\n'.join('| '+k+' | '+str(round(v["bytes"]/2**30,3))+' | '+str(round(v['folders'].get('Temp',0)/2**30,3))+' | '+str(v['verified_models'])+' |'for k,v in g['scan_scope'].items())
table='\n'.join('| '+v["archive_candidate"]+' | '+v['retain']+' | '+str(v['count'])+' | '+format(v['bytes']/2**30,'.3f')+' |'for v in g['matched_npz_pairs'])
protect='\n'.join('- '+k for k in g['retained_delta_sources'])
md="""# 基石少女 V54.1 ｜ 定档与历史清理建议

2026 年 12 月 30 日 · 已验证单文件独立使用，未清除任何历史版本。以下路径均相对于 D:/model。

**优先回收约 5.98 GiB 的同内容旧采样。先不整目录移除任何版本。** 旧工程清除后，定档 B1 的已有几何、材质、动作和时间轴可直接使用。需要重新生成参考动作或重跑历史检测时，仍要保留对应工具链。

## 已定档的内容

- 在 基石少女-V54.1-定档/ 下保留定档文件、双工程存档、对照图和离线验收页。存档同时收录修前 B1 原件与定档版，二者各含 V54 A1 对照。原件 SHA-256 前缀为 970a598f。
- 验证时将压缩包中的定档工程单独解压到空目录，Blender 5.3.1 使用出厂设置、禁用自动执行和网络。26 份图像可解码，无外链库、无未分类外部路径。707 条来源弱引用用于记录历史导入来源，目标失效也不影响当前数据。两场景分别在 F171、037、130、150、160、165 采样，网格与骨架指纹、图像字节和 F037 CPU 实渲像素与出档前一致。原 D 盘没有被改名或断开。
- 原 B1 中 32 条断开目标的失效驱动按已有值固定，B1 可达失效数降至 0。A1 中仍有 26 条历史失效驱动，其他非活动数据有 42 条。独立性验收通过，旧对照数据的全部驱动健康检查未通过。
- 随动针对现有 172 帧重定向动作。未来改用新动作，需要重新计算响应并复查碰撞。MCP 五组为着装静态对照，使用预览色板。正式着色看工程和离线实渲页。
- 这组文件位于同一物理盘。双工程存档可恢复工程，不能抵御整盘故障。

## 第一批可回收的镜像采样

仅处理附带 wireSpace.json 内 matched_npz_pairs.names_sha256 列出的同名 NPZ。逐项哈希一致，合计 3,263 份、6,416,970,118 字节。保留右列及每版独有的 JSON、可见性数据和所有非匹配项。下表仅列候选，并未执行。

| 旧采样 | 保留的同内容来源 | 项数 | GiB |
|---|---|---:|---:|
"""+table+"""

如需恢复，将保留目录内列明的同名文件原样复制到旧路径，并与记录的 SHA-256 校核。第三行只有 525 项一致，不能删除整个目录。未把潜在去重计入实际释放量。

## 按版本处置

| 分组 | 处置 |
|---|---|
| V51.1、V52.1–V52.7、V52.9 | 旧索引已核对模型，当前 B1 动作与预览检查未直接调用这些目录。可优先冷存并复验后清理展开的中间数据。顶层 Temp 合计约 1.12 GiB，未与第一批空间合并。保留版型决定、验收图及原归档。 |
| V51、V51.2、V52、V52.11 | 保留体型、裁片和参考动作来源。尤其 V52.11 的 refs11 是重定向参考制作来源。 |
| V52.8、V52.10、V52.12–V52.16、V53–V53.9 | 当前工具或增量包还需这些路径，保护原位。V53.4/Temp/result.npz 也在旧预览复建路径中。 |
| V53.10–V53.16、V54、V54.1 | 保留工程和回退点。这些目录原有常规 Delivery 包未收录完整 Blender 工程。新双工程包仅覆盖 V54.1 修前与修后。V53.16 两套约 2.48 GiB 的采样逐文件复核无同号相同项，不能按大小判断重复。 |
| V41、V43–V47 | 前期网页、着色、动作与物理分支可以另做冷存审计。本次没有核明其跨工程依赖全部可解，暂不整删。 |
| V25、V42、V48、V49、V50、V50.1、PhysicsResearch、References、工程管理、3D角色网页 | 保留已有关键基线、物理试验、参考资产、恢复工具及网页工程。 |

归档索引 37 份 ZIP 与 46 项模型均匹配。05-cache-deltas.zip 的 58 项均已在内存解码并校核，仍依赖下方 28 个原位源文件，合计 4.502 GiB。当前制作入口读入 24 个历史模块。检查 253 份网页文本没有发现明确版本子路径，未排除动态拼接地址。

## 版本空间快照

16:08 扫描的 39 个目录共 67.866 GiB。逻辑字节与资源管理器显示的实际分配空间可能有差异。本次新增定档目录及后续试算不计入基线。新增定档检测原始样本 V54.1/Temp/study_a49042451d 约 2.51 GiB，先保留。已移除本次临时生成的三轮中间射线输入和隔离核验副本约 8.20 GiB，未动历史数据。

| 版本 | 总计 GiB | 顶层 Temp GiB | 旧索引核对模型项数 |
|---|---:|---:|---:|
"""+grid+"""

## 增量包的原位恢复源

"""+protect+"""

## 工程与存档 SHA-256

"""+"\n".join('- '+f.name+'　'+h(f) for f in A.iterdir() if f.suffix in {'.blend','.zip'} and '核验' not in f.name)
p=A/'基石少女-V54.1-历史清理建议.md';p.write_text(md,'utf8')
z=A/'基石少女-V54.1-核验记录.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as a:
 for f in [*s.glob('*.json'),s/'pre/isolated.json',s/'post/isolated.json',s/'post/F037.png',t/'wireSpace.json',t/'wireSpace.md',t/'sealInactive.json',t/'tieMeasures.json',t/'ridgeSelfD.json',t/'ridgeProfile.json',p]:
  a.write(f,f.relative_to(t).as_posix() if f.is_relative_to(t)else f.name)
 for k in ['sealFinish.py','sealMeasure.py','sealStats.py','sealSub.py','sealOcc.py','ridgeStable.py','ridgeFinish.py','ridgeFinish.npz','tieFinish.py','wireFinish.py','wireFinish.npz','ridgeIsolated.py','tieProxy.py']:
  a.write(M/'Tools'/k,'工作区脚本/'+k)
 a.writestr('使用范围.txt','独立回读使用双工程存档里的说明及脚本。本包记录实际检查值、逐时刻结果、恢复目录和工程制作增量。工作区脚本需原工作目录、历史模块与原始数据。')
with zipfile.ZipFile(z)as a:assert a.testzip() is None;print(len(a.namelist()),z.stat().st_size)
print([(f.name,f.stat().st_size)for f in A.iterdir()])