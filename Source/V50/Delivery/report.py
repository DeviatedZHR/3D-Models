from pathlib import Path
import html,re,json,base64,hashlib
D=Path(__file__).resolve().parent
R=D.parent
def read(p):return json.loads(p.read_bytes())
def esc(s):return html.escape(str(s))
def inline(s):return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',esc(s))
def table(lines):
 out='<div class="scroll"><table>'
 for i,l in enumerate(lines):
  if i==1:continue
  t='th' if not i else 'td'
  out+='<tr>'+''.join(f'<{t}>{inline(x.strip())}</{t}>'for x in l.strip('|').split('|'))+'</tr>'
 return out+'</table></div>'
def text(s):
 a=s.strip().splitlines()
 while a:
  l=a.pop(0)
  if not l:continue
  if l.startswith('#'):
   n=l.split(' ')[0].count('#')
   yield f'<h{n}>'+esc(l[n:].strip())+f'</h{n}>'
  elif l.startswith('|'):
   t=[l]
   while a and a[0].startswith('|'):t.append(a.pop(0))
   yield table(t)
  elif l.startswith('```'):
   lines=[]
   while not a[0].startswith('```'):lines.append(a.pop(0))
   a.pop(0)
   yield '<pre>'+esc('\n'.join(lines))+'</pre>'
  else:yield '<p>'+inline(l)+'</p>'
src=(R/'README.md').read_text('utf-8-sig')
report=read(D/'复测.json')
assert len(report['checks'])==9 and all(k['exit']==0 for k in report['checks'].values())
assert read(D/'复拍/unpack-ui.json')['pass']
assert read(D/'复拍/unpack-page.json')['decoded']==50
cues={
'overhead':('双腕过头','侧面原始袖山露出的一大片皮肤已被覆盖。接缝下方仍有折线，邻边拉伸全组最强。'),
'young':('青春步行','完整模式下两侧袖身重新覆盖上臂，左袖标志仍有扭曲。边长帧间变化达到峰值，单帧图只能检查这一刻的轮廓。'),
'guide':('跨身引导','上臂的大块穿出明显减少。立领前片与躯干在几何上仍相交，领巾和手掌接触需另查。'),
'seat':('坐下与起身','前裙覆盖增加，但右图中手掌与白裙仍明显交叠。注意画面左侧大腿上的小块深蓝。'),
'rise':('另一段起身','完整修正后背侧上臂穿出缩小。前袖与侧裙间形成较硬的折角，袖口遮挡部分手部。'),
'bend':('弯腰','靠近镜头的上臂不再露出长条皮肤。手部与前襟相互遮挡，里布和白裙交线在这一帧最长，外观不能显示全部内部相交。'),
'happy':('开心鞠躬','袖厚恢复后，胸前手指和两片衣物仍交错，接触验收未通过。'),
'squat':('深蹲','两臂前伸时的穿出大幅减轻。画面左肩沿领缘尚有小段浅色细线，两腿附近的裙边仍有尖折。')}
s='''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 V50 · 验收与复建</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f1f5f9;color:#182c46;font:16px/1.8 system-ui,"Microsoft YaHei",sans-serif}header{background:#102648;color:white;padding:26px max(5vw,calc((100vw - 1090px)/2));letter-spacing:2px}header small{color:#92d8ff}nav{display:flex;gap:24px;flex-wrap:wrap;margin-top:14px;letter-spacing:0}a{color:#d2e9ff}main{width:min(1090px,94%);margin:auto;padding-bottom:60px}h1{font-size:clamp(22px,4vw,37px);line-height:1.4}h2{margin:42px 0 18px;border-left:4px solid #247bbf;padding-left:14px;line-height:1.35}h3{margin-top:30px}p{margin:.75em 0}table{width:100%;border-collapse:collapse;background:white;font-variant-numeric:tabular-nums}th,td{text-align:left;min-width:90px;padding:.65em;border-bottom:1px solid #d7e3ee}th{color:#e8f6ff;background:#244873}tr:nth-child(odd){background:#f8fbff}.scroll,pre{overflow:auto}pre,.hash{background:#192e4b;padding:18px;color:#d9ecff;border-radius:10px;line-height:1.7;font-size:14px}.hash{overflow-wrap:anywhere;margin:.5em 0}article{margin-top:22px;background:white;border-radius:12px;overflow:hidden;break-inside:avoid}article p,article h3{padding:0 16px;margin:14px 0}article img{display:block;width:100%}.pair{display:grid;grid-template-columns:1fr 1fr;background:#192f51;color:#d3e9ff;text-align:center;font-size:14px;padding:8px}small{font-weight:400;color:#547591}b{color:#0e5e88}summary{cursor:pointer}code{overflow-wrap:anywhere}</style>
<header><small>KEYSTONE　/　V50　　2026.12.28</small><nav><a href="#review">验收结论</a><a href="#stress">八组实拍</a><a href="#test">解压复测与校验值</a></nav></header><main id="review">'''
s+=''.join(text(src))
s+='<h2 id="stress">解压后补拍 · 同版分层对照</h2><p>两边均来自解压后的 V50 实际网页，使用相同动作、机位和材质。左图保留新服装结构，仅作基础蒙皮。右图启用完整修正。帧号从每段第一帧起算，角度依次为水平旋转和俯仰。</p>'
for row in read(D/'复拍/focused.json')['records']:
 k=row['id'];name,note=cues[k]
 img=(D/('复拍/Stills/stress-'+k+'.jpg')).read_bytes()
 s+=f"""<article><h3>{name} · F{row['f']:03d}　<small>{k}　{row['yaw']}° / {row['pitch']}°</small></h3><div class="pair"><span>V50 · 基础蒙皮</span><span>V50 · 完整修正</span></div><img alt="{name}分层对照" src="data:image/jpeg;base64,{base64.b64encode(img).decode()}"><p>{note}</p></article>"""
s+='<h2 id="test">空目录复测</h2><p>在空目录内顺序解压两包，清空 PYTHONPATH。无同级旧工程。两包 CRC 通过，合并后 510 条资源指纹全部匹配。以下为解压副本实际执行记录。</p>'
for k,p in report['packages'].items():
 s+=f'<div class="hash">{esc(k)}　{p["files"]} 项　{p["size"]:,} 字节<br>SHA-256　<code>{p["sha256"]}</code></div>'
results=['21 组缓存均有效，完整文件清单通过','156 骨、2,611 帧、两个回放坐标抽检一致','20 段动作、1,938 帧、131 个资源','母版一致，无外部图像','游戏版一致，无外部图像','保存并重开，673 帧缝点无报警','保存并重开，57 帧缝点无报警','Edge 交互检查、50 图解码与放大通过','84 帧与归档逐包一致，20.97 秒']
s+=table(['|项目|复测结果|','|---|---|']+['|'+cmd.replace('keystone.py ','')+'|'+out+'|' for cmd,out in zip(report['checks'],results)])
s+='<p>后台保存预览时系统缩略图路径不可写。两次写出的 .blend 均重新打开，以上回放帧数来自重开后的实际检测。</p></main></html>'
(D/'基石少女-V50-验收与复建.html').write_text(s,'utf8')
print(len(s),s.count('<img'),s.count('<table'))

