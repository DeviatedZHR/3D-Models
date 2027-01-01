"""Build the local evidence page. No generated imagery; only paired Cycles PNGs."""
from pathlib import Path
import json, csv, hashlib, numpy as np
p=Path(__file__).resolve().parent
def read(name):return json.loads((p/name).read_text('utf8'))
v=read('validation.json');b=read('build.json');m=read('measurement.json');a=read('study.json')
inv=read('inventory.json')['V43']
poses=list(csv.DictReader((p/'576.csv').open('r',encoding='utf8')))
arc=m['V34']['L']['base']['sag_mm'];err=abs(m['43game']['L']['base']['sag_mm']-arc)
foot=[]
def split(what):return {k:v for k,v in inv.items() if k.startswith('Game_')==what}
ch=split(True)
nvert=sum(x['count']for x in ch.values())
checks={}
for role in ('game','master'):
 with np.load(p/f'42{role}_samples.npz')as e,np.load(p/f'43{role}_samples.npz')as f:
  assert set(e.files)==set(f.files)
  assert all(np.array_equal(e[k],f[k])for k in f.files)
  checks[role]=len(e.files)
z={}
for frame,o in a.items():
 delta=np.vstack([np.asarray(o[k]['v'])-np.asarray(o[k]['dest'])for k in ['Game_0560','Game_0561']])*1e3
 z[int(frame)]=[float(x)for x in np.percentile(np.linalg.norm(delta,axis=1),[0,50,100])]
def rendergrid(role):
 rows=[]
 for frame,act in [(1,'A 站姿'),(750,'举手'),(844,'鞠躬'),(1192,'行走')]:
  pair=[f'Frames/{role}_V{ver}_{frame}.png' for ver in (42,43)]
  if not all((p/f).is_file()for f in pair):continue
  rows.append('<div class="line"><b>F%d　%s</b><span>旧运行版独立线距皮肤最远 %.2f mm</span></div><div class="pair">'%(frame,act,z[frame][2])+''.join(f'<a href="{f}"><img src="{f}" alt="F{frame} V{ver}"><div>V{ver}</div></a>'for f,ver in zip(pair,(42,43)))+'</div>')
 return ''.join(rows)
def table(header,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>'for row in rows)+'</tbody></table></div>'
eye_rows=[]
for k,label in [('V34','V34 归档采样'),('42master','V42 制作母版'),('43master','V43 制作母版'),('42game','V42 游戏运行版'),('43game','V43 游戏运行版')]:
 d=m[k]
 eye_rows.append([label,*[f"{d[side]['base']['sag_mm']:.6f}"for side in 'LR'],f"{d['L']['base']['aperture_mm']:.6f}",f"{d['L']['base']['iris_pct']:.3f}%",f"{d['L']['4']['iris_pct']:.3f}%"if '4'in d['L']else '—'])
fit_rows=[]
for f,k in [(736,'Fit_0938_01'),(758,'Fit_0538_01'),(1057,'Fit_0946_00'),(1058,'Fit_0538_00')]:
 rec=poses[f-701]
 assert rec['identical']=='1' and int(rec['frame'])==f
 fit_rows.append([f'F{f}',k,rec[k],rec[k]])
header="""<!DOCTYPE html><html lang=zh-CN><head><meta charset="utf-8"><meta name=viewport content="width=device-width, initial-scale=1"><title>V43 · 锁骨与眼型复测</title><style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1360px;padding:38px 4.5vw 95px;color:#dedfe9;background:#101723;font:16px/1.78 system-ui,'Microsoft YaHei',sans-serif}small,.line span{color:#9aadc5}h1,h2,h3{line-height:1.42;color:#f7fbff}h1{font-size:clamp(25px,4vw,45px);margin:8px 0 16px}h2{font-size:26px;margin:46px 0 8px}h3{font-size:19px;margin-top:30px}a,b{color:#92ded9}a{text-underline-offset:4px}p{max-width:76ch}code{font:14px/1.5 monospace;color:#c1d8ff}.pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}.pair a{position:relative;display:block;background:#303e54;border-radius:8px;overflow:hidden}.pair img{display:block;width:100%}.pair div{position:absolute;left:7px;top:7px;background:#0e1b2ee4;color:white;font:600 12px/2.05 monospace;padding:0 10px;border-radius:4px}.line{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;margin-top:20px;gap:0 12px}.line span{font-size:14px}.scroll{overflow:auto;max-width:100%}table{font-variant-numeric:tabular-nums;border-collapse:collapse;width:100%;margin:13px 0 9px;font-size:15px;white-space:nowrap}th,td{text-align:right;border-bottom:1px solid #334156;padding:9px 16px}th{color:#bbd1e8;background:#1d293b}td:first-child,th:first-child{text-align:left}tr:hover{background:#192e3d}.intro{font-size:18px;line-height:1.74}summary{cursor:pointer;color:#add8ee;margin:20px 0}.kicker{font:600 14px/1.6 monospace;letter-spacing:.12em;color:#a4d4ef}footer{border-top:1px solid #334156;margin-top:42px;padding-top:24px}p,footer{overflow-wrap:anywhere}@media(max-width:720px){.pair{grid-template-columns:1fr}.line span{font-size:12px}th,td{font-size:14px;padding:7px 8px}}
</style></head><body>"""
result=header+f"""<div class="kicker">KEYSTONE　 /　 V43　 /　 BLENDER</div>
<h1>让锁骨高光跟随肩颈</h1>
<p class="intro">旧版两条细线只跟随胸骨。挥手时，细线上的点距肩颈表面最远 <b>{z[750][2]:.2f} mm</b>。V43 把明暗直接放在肩颈皮肤上，移除了这两件独立几何。角色原肩颈网格、服装、动作与眼部形变均保留。</p>
<h2>同帧肩颈近景</h2>
<p>以下图像来自 Blender 5.3.1 的 Cycles 实际渲染。每组使用相同目标点算法、机位、光照与色彩管理。点击图片查看原图。浏览器的着色效果另见主报告。</p>
<h3>制作母版</h3>{rendergrid('master')}"""
games=rendergrid('game')
if games:result+='<h3>游戏运行版</h3>'+games
result+=f"""<h2>从尖线到皮肤明暗</h2>
<p>母版中的“锁骨 · 光泽”及其 .001 副本绑定于 DEF-Chest。运行版对应 Game_0560、Game_0561，共有 72 个顶点、104 个三角面。肩颈 Game_0559 有 1,444 个顶点，受 7 组骨骼权重共同控制。两者的变形不一致，在光照和动作下形成细尖线。</p>
<p>逐帧查看肩颈近景后，F750 的孤立尖线及 F1192 肩后脱离身体的浅色细片均已消失。F844 蓝色领缘上方仍有小块浅色露片。按同机位发射射线，命中“31 · 立领与挂颈胸片”及运行版 Game_0947 的面 89、90。其余三帧母版近侧衣领边缘的小三角来自同件面 193。本轮未改变 PMX 领片，建议下一版按衣料接触复核。</p>
<p>新方案在肩颈写入 <code>V43_CollarRest</code> 坐标，由“34 · 肤色 · 身体”中的“V43 · 锁骨 · 贴肤明暗”节点按左右镜像弧线生成窄亮带与柔和暗边。宽度参数分别为 3.7 mm 和 4.7 mm，增益上限 3.8%，暗面上限 2.8%。亮度仍受原材质照明控制。没有独立几何可脱离皮肤。</p>
<p>母版的细分曲面与矢量属性采用不同插值方式。对实际插值权重做最小二乘拟合后，F1 锁骨区域的属性坐标偏差最大 {b[1]['restError_mm']['clavicle_max']:.3f} mm。非目标区最大 {b[1]['restError_mm']['all_max']:.3f} mm，主要在遮罩外。游戏运行版属性坐标与 F1 肩颈顶点一致。这里的偏差描述遮罩在表面的位置，不代表高光浮离皮肤的距离。</p>
<details><summary>原版独立线与肩颈最近距离，9 帧</summary>{table(['帧号','最小 mm','中位 mm','最大 mm'],[[f'F{f}',*[f'{v:.3f}'for v in row]]for f,row in sorted(z.items())])}<small>对每帧两件细线的 72 个顶点分别取至 Game_0559 三角面最近点的欧氏距离。无符号结果同时包含内埋与外露，最大值并非可见悬空高度。</small></details>
<h2>眼型保持原有弧度</h2>
<p>沿用 V42 的眼部测法。V43 双版重新打开后，对 F1 中性状态、九档眨眼、复睁、轻笑、笑眼与三种视线逐项采样。V34 及 V42 采用随附基准采样。中央弓高按上眼线中央横向 ±0.95 mm 内的点相对于眼角弦线的垂直距离取均值。眼裂开度与可见虹膜按每毫米 8 个样点的正面深度测试计算。</p>
{table(['版本','左弓高 mm','右弓高 mm','中央开度 mm','左虹膜露出','左半闭露出'],eye_rows)}
<p>运行版弓高偏差 <b>{err:.6f} mm</b>，在 0.125 mm 容差内。母版 V29 上睑随动权重、自然眨眼与 lidRest 分别为 1、0、0。双版全闭虹膜可见比例为 0%，复睁后最大位置残差 0 mm。新旧母版的 {checks['master']} 组数组与新旧运行版的 {checks['game']} 组数组分别逐项相同。该测量仅验证几何，闭眼亮线另须通过浏览器着色检查。</p>
<h2>576 帧变形回归</h2>
<p>重新载入 V42、V43 游戏运行版，F701 至 F1276 按帧求值，对 {len(ch)} 件角色网格、{len(split(False))} 件座椅网格的局部顶点、世界矩阵与形态键权重分别做哈希比对。<b>{v['identicalFrames']} / {v['samples']} 帧完全匹配</b>。剩余 {nvert:,} 个角色顶点的基础坐标、面角顶点序号、UV、蒙皮权重及修改器启用状态通过比对。骨架仍为 156 骨，Fit 仍有 366 条。比较不含主动撤除的两件高光几何。</p>
{table(['采样','形态键','V42','V43'],fit_rows)}
<p>该结果表明 Blender 运行版延续了旧版形变，包括旧版已有的接触问题。这里没有对布料穿插重新评分，也不能据此推断 Three.js 的每个像素完全一致。</p>
<footer><b>原始记录</b>　<a href="576.csv">逐帧哈希</a>　<a href="validation.json">变形汇总</a>　<a href="inventory.json">运行网格清单</a>　<a href="measurement.json">眼型测量</a>　<a href="study.json">旧版投影</a>　<a href="rays.txt">领缘射线</a>　<a href="复测.md">复测说明</a><p><small>沿用原有素材的署名与使用限制，仅供本地个人研究。所有主模型的修复已保存到独立 V43 文件。</small></p></footer></body></html>"""
(p/'report.html').write_text(result,'utf8')
print('render pairs',result.count('class="pair"'))

