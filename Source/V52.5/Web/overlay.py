from pathlib import Path
import json,base64
D=Path(__file__).resolve().parents[1]
temp=D/'Temp'
curve=json.loads((D/'Audit/projection.json').read_bytes())['svg']
def url(p):
 return 'data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode()
ref=url(D/'References/ref6.png')
def frame(u):
 return '<image x="-933" y="-3558" width="3840" height="5121" href="'+ref+'"/>' if u=='ref' else '<image width="1140" height="1050" href="'+url(D/('Review/R'+u+'-match.webp'))+'"/>'
def tile(code,label,sub,base,layer='',line=''):
 extra=('<g opacity=".5">'+frame(layer)+'</g>')if layer else ''
 if line:extra+='<path d="'+curve[line]+'" fill="none" stroke="#082744" stroke-width="6.2" opacity=".84"/><path d="'+curve[line]+'" fill="none" stroke="#76ffe8" stroke-width="3.6"/>'
 return f'<section><div class="cap"><b>{code}</b><strong>{label}</strong><span>{sub}</span></div><svg viewBox="0 0 1140 1050">{frame(base)}{extra}</svg></section>'
html="""<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;padding:39px 44px;background:#eff3f9;color:#132c54;font:24px "Microsoft YaHei",sans-serif}header,.cap{display:flex;align-items:center}header{justify-content:space-between;height:90px}header b{font-size:48px;font-weight:650}header div{letter-spacing:2px;color:#506e91;font-size:24px}.lead{margin:8px 0 28px;color:#455b78;font-size:25px}article{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}section{background:white;border-radius:16px;overflow:hidden}.cap{padding:20px;height:85px;gap:15px}.cap b{color:#426995;font-size:22px}.cap strong{font-size:28px}.cap span{margin-left:auto;font-size:22px;color:#536888}svg{width:100%;display:block}footer{display:flex;align-items:center;gap:32px;margin-top:24px;font-size:23px;line-height:1.65;background:#162d51;padding:22px 34px;color:#eef6ff;border-radius:12px}footer b{color:#95eadd;flex-shrink:0;font-size:26px}</style>
<header><b>胸扣轮廓与视频原画</b><div>基石少女　 /　 V52.5　　·　　参考帧 05.48 s</div></header>
<div class="lead">按两翼跨度、方向和中心位置匹配视角。上排比较造型，下排检查重叠位置。青线由三维网格投影得到，已计入丝带遮挡。</div><article>"""
html+=tile('01','《下载（6）》','原画局部','ref')
html+=tile('02','H2','上版 · T3','H2')
html+=tile('03','H2.1','原版穿带环','H21')
html+=tile('04','H2 轮廓','原画底图','ref',line='H2')
html+=tile('05','H2.1 轮廓','原画底图','ref',line='H21')
html+=tile('06','H2.1 叠图','模型 50%','ref',layer='H21')
html+='</article><footer><b>如何读图</b><div>参考画面裁取 380 × 350 像素。使用同一台近似正交相机，俯角 20.5°，画面内旋转约 5.9°。没有对模型图做局部拉伸。<br>原画中央的垂尖与丝带纹样未照搬。H2.1 沿用 H0 穿带环和原始图集，重点对照星冠、环面、翼尖与下耳。</div></footer>'
(temp/'overlay.html').write_text(html,'utf8')
(temp/'sheets.json').write_text(json.dumps([dict(tag='overlay',w=2296,h=1908,name='基石少女-V52.5-原画叠图.png')],ensure_ascii=False),'utf8')

