from pathlib import Path
import csv,json,hashlib
import numpy as np
P=Path(__file__).resolve().parent
S=P.parent/'Scratch/Overhead'
rows=list(csv.DictReader((P/'audit.csv').open(encoding='utf8')))
assert len(rows)==114
data=lambda k:np.array([float(q[k])for q in rows]).reshape(2,-1)
lines=['# V47 双腕过头压力测试','',
'新增 57 帧合成动作，24 Hz。此项独立于原有 17 轨，未并入冻结验收。以 both 第一姿态和 FK 控制值起步，双腕沿前上方弧线到达头顶上方再恢复。用 Blender IK 极向控制肘部，未新增体形、动作触发条件或专项修补。','',
'F029 左右腕高 1,731.0 与 1,727.3 mm，分别超过头骨原点 290.12 和 286.40 mm，超过当帧 0538、0539 两件发顶最高点 61.85 和 58.14 mm。双腕同时高过发顶共 21 帧。','',
'[三层投影抽查.html](三层投影抽查.html) 覆盖 8 个姿态。全部 57 帧的两套结果见 audit.csv。','',
'| 区域 | 相交帧数 | 累计三角对次 | 单帧峰值对数 | 交线总长 mm | 无遮挡投影 ≥12 mm 帧 |',
'|---|---:|---:|---:|---:|---:|']
fmt=lambda a:' → '.join(f'{v:,.0f}'for v in a)
for k,name in zip('self upper_self body_short short torso_arm_sleeve arm_main upper_main sleeve_main cuff_main hand_main'.split(),['身体自交','其中上肢和躯干','身体与安全裤','安全裤自交','躯干及手臂与袖部','上臂及前臂与主衣','躯干与主衣','袖筒与主衣','袖口与主衣','手与主衣']):
 q=data(k+'_pairs')
 vis=fmt((data(k+'_visible')>=12).sum(1))if k+'_visible'in rows[0]else '—'
 lines.append('| '+' | '.join([name,fmt((q>0).sum(1)),fmt(q.sum(1)),fmt(q.max(1)),fmt(data(k+'_mm').sum(1)),vis])+' |')
lines+=['','每栏从线性蒙皮到冻结的 V47 姿态和服装自动修正。人体自交排除共享顶点面。肩颈及躯干、两臂含近腕区域与袖部使用原验收材质组，主衣为 0940、0944、0946。无遮挡投影取八个固定方向的最大单向交线长度，仅作视线提示。详见 Validation/口径.md。','',
'身体自交仍集中在上半身，且峰值未降。自动处理消除了手和宽袖口与主衣的交线，袖筒与主衣的相交帧却明显增多，躯干及手臂与袖部相交峰值也上升。极限过头姿态仍需肩腋体积和袖窿适配。','',
'复算依次执行 raise.py（首个参数传 Blender 可执行路径）、auto.py、measure.py、plot.py、report.py。沿用 V47 的原始导出、身体和服装模块，增量按网页的 0.01 mm 步长量化。投影采用工程色和双面深度检测。','',
'overhead.bin SHA-256　'+hashlib.sha256((P/'overhead.bin').read_bytes()).hexdigest()]
lines.extend(['','复查 F029 自动结果，360 对自交全部位于手部内部，左 171 对、右 189 对。不能将此峰值归因于腋下。正面投影中衣袖对上臂的覆盖改善，手掌及腕部仍有形变风险。'])
(P/'补充记录.md').write_text('\n'.join(lines),'utf8')
imgs=(S/'imgs.json').read_text()
html="""<!DOCTYPE html><html lang=zh-CN><meta charset=utf-8><title>V47 双腕过头 · 投影抽查</title><style>body{background:#eef4f8;color:#14344a;font:15px system-ui;margin:auto;padding:15px;max-width:1070px;text-align:center}button{padding:8px 15px;background:white;border:0;border-radius:6px;margin:4px;color:inherit;cursor:pointer}button.on{background:#157970;color:white}div{display:grid;grid-template-columns:repeat(3,1fr);margin:12px auto}img{width:100%;border-radius:10px}h2{margin:6px}</style><h2>V47　双腕过头　·　独立压力测试</h2><p>上排为原始蒙皮，下排为通用自动修正。三列共用正面机位，采用工程色。</p><nav></nav><div><b>连续身体</b><b>身体与安全裤</b><b>全套服装</b></div><img alt="分层投影"><script>
const shots="""+imgs+"""
for(let k in shots){let b=document.createElement('button');b.textContent='F'+k.padStart(3,'0');b.onclick=()=>{document.querySelectorAll('button').forEach(t=>t.classList.toggle('on',t===b));document.querySelector('img').src='data:image/webp;base64,'+shots[k]};document.querySelector('nav').append(b);if(k==29)b.click()}
</script></html>"""
(P/'三层投影抽查.html').write_text(html,'utf8')

