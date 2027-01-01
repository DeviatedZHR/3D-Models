"""Build the self-contained chart and tables from verified V42 output."""
import json, csv, hashlib, html
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent/'Review';A=D.parent/'Site/assets'
R.mkdir(exist_ok=True)
def get(name):return json.loads((D/name).read_text('utf8'))
def rows(name):return list(csv.DictReader((D/name).read_text('utf-8-sig').splitlines()))
def fmt(n):return f'{float(n):.6f}'
def size(items):return sum((A/k).stat().st_size for k in items.split())
m=get('validation.json');data=rows('metrics.csv');parts=rows('parts.csv');gl=get('glb_import.json')
assert len(data)==576 and gl['triangles']==m['triangleCount']
assert hashlib.sha256((D/'Keystone42.glb').read_bytes()).hexdigest()==m['gltfSha']
frames={719:'待机',736:'挥手进入',750:'腕部举高',758:'发梢与袖口',784:'挥手收势',813:'行礼开始',844:'前倾',883:'行礼结束'}
body=[];peaks=[]
for f,desc in frames.items():
 result=next(r for r in m['examples']if r['frame']==f)
 current=[r for r in parts if int(r['sourceFrame'])==f]
 nonEye=max((float(r['V41_V42_max_mm']),r['mesh'])for r in current if r['mesh']not in ('Game_0010','Game_0422','Game_0423'))
 peaks.append(nonEye[0])
 body.append(f"<tr><td>F{f}　{desc}</td><td>{fmt(result['rms'])}</td><td>{fmt(result['peak'])}</td><td>{result['paired_peak']:.4f}</td><td>{nonEye[0]:.5f}</td></tr>")
def x(f):return 62+(int(f)-701)*901/575
def y(mm):return 213-10000*float(mm)
def poly(field):return ' '.join(f"{x(a['sourceFrame']):.2f},{y(a[field]):.2f}" for a in data)
ticks=''.join(f'<line x1="62" y1="{y(t)}" x2="963" y2="{y(t)}" stroke="#34475e"/><text x="49" y="{y(t)+4}" text-anchor="end">{t:.3f}</text>'for t in [0,.005,.010,.015])
ticks+=''.join(f'<text x="{x(f)}" y="238" text-anchor="middle">F{f}</text>'for f in [701,750,844,923,1000,1065,1192,1276])
graph=f"""<svg viewBox="0 0 1018 252" role="img" aria-label="576帧的最大误差与均方根走势，最大误差出现在F923"><g fill="#c3cfe4" font-size="12" font-family="Consolas,monospace">{ticks}
<rect x="{x(719):.1f}" y="29" height="184" width="{x(883)-x(719):.1f}" fill="#60dac1" opacity=".07"/><text x="{x(719)+10:.1f}" y="48" fill="#8fe9d7">F719 — F883</text>
<polyline fill="none" stroke="#f4c27c" stroke-width="1.4" points="{poly('max_mm')}"/><polyline fill="none" stroke="#83e4d0" stroke-width="1.6" points="{poly('RMS_mm')}"/>
<circle cx="{x(923)}" cy="{y(m['peak'])}" r="4" fill="#f4c27c"/><text x="{x(923)+8:.1f}" y="39" fill="#ffcf98">F923 · {m['peak']:.5f} mm</text></g></svg>"""
negative=''.join(f'<tr><td>F{f}</td><td>{key}</td><td>{val:.6f}</td></tr>'for f,(key,val)in zip([736,758,1057,1058],m['inputs'].items()))
report=f"""<section id="asset42" lang="zh-CN">
<style>
#asset42{{font:16px/1.75 'Segoe UI','Microsoft YaHei',sans-serif;color:#eef3fc;background:#101b2a;border:1px solid #293e54;border-radius:14px;max-width:1440px;margin:20px auto;padding:clamp(14px,3vw,38px);box-sizing:border-box}}
#asset42 h2,#asset42 h3{{color:#f3f5ff;line-height:1.38;margin:.8em 0 .4em}}#asset42 h2{{font-size:clamp(23px,2.35vw,32px)}}#asset42 h3{{font-size:21px}}
#asset42 p{{color:#c4d1e1;margin:.7em 0}}#asset42 b,#asset42 small,#asset42 summary{{color:#87e5d2}}#asset42 small{{letter-spacing:.11em;font:600 13px Consolas,monospace}}
#asset42 .box{{overflow:auto}}#asset42 table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:15px}}#asset42 th,#asset42 td{{border-bottom:1px solid #32465c;text-align:right;padding:9px 11px;white-space:nowrap}}#asset42 td:first-child,#asset42 th:first-child{{text-align:left}}#asset42 th{{color:#abbee0}}
#asset42 .split{{display:grid;grid-template-columns:1fr 1fr;gap:28px}}#asset42 .split>div{{min-width:0}}#asset42 svg{{width:100%;height:auto;background:#0c1623;display:block;border-radius:9px}}#asset42 code{{font-family:Consolas,monospace;color:#dae4ff;overflow-wrap:anywhere}}#asset42 summary{{cursor:pointer}}#asset42 .gold{{color:#ffd096}}@media(max-width:800px){{#asset42 .split{{grid-template-columns:1fr;gap:4px}}}}
</style>
<small>KEYSTONE　/　GEOMETRY &amp; MOTION　·　42</small>
<h2>从 Blender 到网页，动作幅度有没有丢失？</h2>
<p>使用同一正式 V42 运行版和实际站点的加载器、动作模块。逐帧读取 JavaScript 的形态偏移与骨矩阵，在 CPU 上按四权重蒙皮，再与 Blender 对象求值后的世界坐标配对。576 帧共核对 <b>{m['samples']:,}</b> 点次，整体 RMS 为 <b>{m['RMS']:.6f} mm</b>。全片峰值位于 F923 的挂颈内裙与裙摆，约 <b>{m['peak']:.5f} mm</b>。</p>
<p><span class="gold">橙线　每帧最大位移差</span>　<b>绿线　均方根误差</b>　阴影区为网站默认动作。均以毫米计。</p>{graph}
<p>以上用 Node.js 运行网页实际模块，并以 Blender 作独立参考。数值反映蒙皮计算与量化损失，不能解释所有画面差异，也没有替代浏览器 GPU 的渲染测试。</p>
<h3>八个动作时刻的同点复核</h3>
<div class="box"><table><thead><tr><th>原动作时刻</th><th>V42 导出 RMS</th><th>V42 导出峰值</th><th>与 V41 全身差</th><th>与 V41 其余 128 件差</th></tr></thead><tbody>{''.join(body)}</tbody></table></div>
<p>前两列比较 V42 网页计算和修正后的 V42 运行版。后两列按共用源顶点号，配对两版均能追溯的 {m['pairedUnique']:,} 个点，记录最大值。单位均为 mm。排除本轮重建的脸部和双侧眼睑三件后，最大差为 {max(peaks):.5f} mm。两版使用相同源帧，未附加待机呼吸和鼠标跟随，也未平移对齐。</p>
<div class="split"><div><h3>骨架、绑定与幅度</h3>
<p>GLB 标准骨骼动画共 312 条曲线，每骨都写入四元数与局部平移。网页从相同取样构建世界骨调色板，根位移只走一次。F719–883 的全部 156 根骨和 V41 同期位置峰值差 {m['jointPeakVsLegacy']:.6f} mm。</p>
<p>在空白 Blender {gl['application']} 里独立导入 GLB，读取到 {gl['bones']} 根骨、{gl['triangles']:,} 个三角面和 {gl['materials']} 个材质。抽查原点、双腕及头部，分散时刻的骨位峰值差 {m['glbBonesMM']:.6f} mm。此路径单独验证 GLB 骨轨，未叠加旁路形态。</p></div>
<div><h3>保留全部负权重</h3>
<div class="box"><table><tr><th>帧</th><th>对应曲线</th><th>实测权重 %</th></tr>{negative}</table></div>
<p>366 条 Fit 全部保留。两侧袖箍与星扣上有 4 个修正键的有效偏移为空，仍保留编号与系数。网页常用段有 {m['negativeWeb']:,} 个负样本，全片共 {m['negative']:,} 个。沿用 V41 低于 −0.001 个百分点的统计口径时为 105,291 个。</p></div></div>
<h3>混合资产及传输开销</h3>
<div class="box"><table><tr><th>数据通路</th><th>文件合计，字节</th><th>采样时刻</th></tr>
<tr><td>V41 原生数据</td><td>{size('legacy.json mesh.gz'):,}</td><td>719–883</td></tr>
<tr><td>V42 GLB 和常用动作</td><td>{size('model.json character.glb.gz motion.gz'):,}</td><td>719–883</td></tr>
<tr><td>V42 GLB 和完整动作</td><td>{size('full.json character.glb.gz full.gz'):,}</td><td>701–1276</td></tr></table></div>
<p>表中只统计模型、动作与映射表，贴图、引擎和页面另计。完整动作包与互动动作包择一加载。标准 GLB 承载 165 帧常用骨骼动作，另有按角色需要压缩的有符号修正、表情与预采样骨调色板。单独打开 GLB 只能复核几何、绑定和基础骨动，完整外观需要网页材质与旁路包。</p>
<details><summary>属性、拆点与误差来源</summary>
<p>源网格 {m['vertexCount']:,} 顶点，按角法线、两套 UV、颜色和切线方向拆为 {m['splitCount']:,} 个渲染顶点。原 V41 网页有 142,454 面，V42 从正式 Blender 工程读取全部 142,455 面。差 1 面来自 V41 FBX 回读时滤去的原始重叠三角面。保留原网格，未再次减面。</p>
<p>主 UV 与第二 UV 最大分量差分别为 {m['UV0']:.3g}、{m['UV1']:.3g}。18 件含线性色，最大分量差 {m['color']:.3g}。三件上额外的全白冗余色层未重复写入 GLB。镜像 UV 按手性重算切线。法线按有符号 8 位量化，夹角 P95 为 {m['normal'][1]:.3f}°，最大 {m['normal'][2]:.3f}°。四权重归一化后最大单项差 {m['weights']:.3g}。正式运行网格与网页的基础坐标逐项相等。</p>
<p>源数值和明细保存在 Export/validation.json、metrics.csv 和 parts.csv。位置差值仅描述形状迁移，原版手掌与前襟的交叠、布料硬折需另看实机图和接触检测。</p>
<p>GLB SHA-256　<code>{m['gltfSha']}</code></p></details></section>"""
(R/'asset.html').write_text(report,'utf8')
print(len(report),max(peaks))

