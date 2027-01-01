"""Prepare the common-camera comparison from local frames and projected geometry.
Run sheets.ps1 to assemble and print the finished plate. No source file is edited.
"""
import argparse
from html import escape
import json
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
work = root / 'Temp'
parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group()
mode.add_argument('--draft', action='store_true')
mode.add_argument('--preview', action='store_true')
args = parser.parse_args()
suffix = '-draft' if args.draft else '-preview' if args.preview else ''
tag = 'overlay'+suffix
data = json.loads((work/'scale.json' if args.draft else root/'Audit/projection.json').read_bytes())
stats, curves = data['stats'], data['paths']
original, camera = data['original'], data['estimated_match']
crop_x,crop_y,crop_w,crop_h = data['crop']
sw,sh = data['source']
mw,mh = 1440,1140
scale = mw / crop_w
assert scale * crop_h == mh and crop_x+crop_w <= sw and crop_y+crop_h <= sh
rows = ['ref','RH0','RH21','RK1','RK2','RK3','RP1','RP2','RP3']
if not args.draft:
    for code in rows[1:]:
        assert code in stats and curves[code].startswith('M') and curves[code].endswith('Z'),code

def frame(path, size):
    with path.open('rb') as src:
        b = src.read(32)
    if b.startswith(b'\x89PNG\r\n\x1a\n'):
        wh = struct.unpack_from('>II',b,16)
    else:
        assert b[0:4] == b'RIFF' and b[8:12] == b'WEBP',path
        assert int.from_bytes(b[4:8],'little')+8 == path.stat().st_size,path
        if b[12:16] == b'VP8X':
            wh = tuple(1+int.from_bytes(b[j:j+3],'little') for j in (24,27))
        elif b[12:16] == b'VP8L':
            a = int.from_bytes(b[21:25],'little')
            wh = (1+(a&16383),1+((a>>14)&16383))
        else:
            assert b[12:16] == b'VP8 ',path
            wh = tuple(a & 16383 for a in struct.unpack_from('<HH', b,26))
    assert wh == size,(path,wh,size)
    return escape(path.resolve().as_uri(),quote=True)

ref = frame(root/'References/ref6.png',(sw,sh))
ref_tag = f'<image x="{-scale*crop_x}" y="{-scale*crop_y}" width="{scale*sw}" height="{scale*sh}" href="{ref}"/>'
wg = original['wings']
lp = original['lapel']
gap = original['peak_y'] - original['tooth_y']
labels = {'RH0':'原版','RH21':'上版','RP1':'弧形底座','RP2':'胸前曲面','RP3':'翻领牵拉'}

def tile(code):
    svg = f'<svg viewBox="0 0 {mw} {mh}">{ref_tag}'
    if code == 'ref':
        title,desc,kind = '原画','视频估读','original'
        ratio,reserve,metal = f'{wg/lp*100:.1f}%',f'{gap/wg*100:.1f}%','—'
    else:
        key = 'RK3' if args.draft and code not in stats else code
        a = stats[key]
        title = 'H2.1' if code=='RH21' else code[1:]
        kind = code[1]
        desc = labels[code] if code in labels else f'{a["width"]/stats["RH0"]["width"]*100:.0f}%'
        if key!=code:
            desc='排版占位'
        ratio,reserve,metal = f'{a["ratio"]:.2f}%',f'{a["reserve"]:.2f}%',f'{a["areaVsH0"]:.1f}%'
        assert abs(a['ratio']-a['span_px']/a['lapel_px']*100) <= .0051
        assert abs(a['reserve']-a['white_field_px']/a['span_px']*100) <= .0051
        model = frame(root/'Review'/f'{key}-match.webp',(mw,mh))
        svg += f'<image width="{mw}" height="{mh}" opacity=".38" href="{model}"/>'
        path = escape(curves[key],quote=True)
        svg += f'<g fill="none" stroke-linejoin="round"><path d="{path}" stroke="#092239" stroke-width="6.9" opacity=".84"/><path d="{path}" stroke="#78ffe9" stroke-width="3.6"/></g>'
    svg += '</svg>'
    cap = f'<div class="cap {kind}"><div class="name"><b>{title}</b><em>{desc}</em></div>'
    for text,value in [('翼宽比',ratio),('留白比',reserve),('金属面积',metal)]:
        cap += f'<div><span>{text}</span><strong>{value}</strong></div>'
    return '<section>'+cap+'</div>'+svg+'</section>'

style = """
*{box-sizing:border-box}
html{background:#eef3fa;overflow:hidden}
body{margin:0;color:#172f53;font:32px "Segoe UI","Microsoft YaHei",sans-serif;transform-origin:0 0;font-variant-numeric:tabular-nums}
.banner{height:8px;background:linear-gradient(90deg,#234065 0 23%,#3978a3 23% 50%,#26807e 50% 100%)}
main{padding:0 56px}
header,.series,.name,footer{display:flex;align-items:center}
header{height:199px;justify-content:space-between}
h1,p{margin:0}
h1{font-size:64px;letter-spacing:2.2px;color:#132b4f}
p{color:#465e7c;font-size:32px;line-height:1.5;letter-spacing:.8px;margin-top:8px}
.series{gap:25px}
.series div{text-align:right}
.series b{font-weight:600;letter-spacing:1.8px;font-size:37px}
.series span{font-size:28px;display:block;margin-top:12px;letter-spacing:2px;color:#5a6d86}
.series strong{border-left:2px solid #a7b8ce;font-size:78px;line-height:1.02;padding-left:25px;color:#284a76;font-weight:500}
article{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
section{border-radius:12px;overflow:hidden;background:#c0cede}
.cap{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;height:105px;align-items:center;background:#435977;color:white;white-space:nowrap}
.cap.K{background:#23557f}.cap.P{background:#155f66}.cap.original{background:#21385a}
.name{padding-left:30px;gap:23px}
.name b{font-size:46px;color:white}
.name em{font-size:32px;font-style:normal;color:#f1f5fe}
.cap div:not(.name){text-align:center;border-left:1px solid #ffffff52}
.cap span{display:block;font-size:24px;line-height:1.3;letter-spacing:2px;color:#deebfc}
.cap.P span{color:#c9eee9}
.cap strong{display:block;line-height:1.23;font-size:38px;font-weight:600}
svg{display:block;width:100%;height:auto;overflow:hidden}
footer{height:160px;justify-content:space-between;line-height:1.65;font-size:29px;letter-spacing:.55px;color:#465e7c}
footer b{font-weight:650;color:#1b3557}
footer div:last-child{text-align:right}
"""

# All nine tiles share the source crop. The whole scene is scaled only in preview mode.
cell_w = 1080
cell_h = int(cell_w*mh/mw)
width = 3*cell_w+2*20+2*56
height = 8+199+3*(105+cell_h)+2*20+160
zoom = min(1440/width,1400/height) if suffix else 1
prefix = '排版样张　' if args.draft else ''
html = f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{style}</style>
<body style="width:{width}px;transform:scale({zoom})"><div class="banner"></div><main>
<header><div><h1>{prefix}翻领对齐后的胸扣轮廓</h1>
<p>按蓝色翻领的宽度和方向统一视角。模型以 38% 不透明度叠在原画上，青线标出可见的胸扣金属轮廓。</p></div>
<div class="series"><div><b>基石少女　V52.6</b><span>胸扣与丝带　/　原画叠图</span></div><strong>04</strong></div></header>
<article>{''.join(map(tile,rows))}</article>
<footer><div><b>翼宽比</b>　两翼跨度 ÷ 蓝色翻领宽度，原画约 {wg} ÷ {lp} 像素。　　<b>留白比</b>　白领中齿至星尖的竖直距离 ÷ 两翼跨度，原画约 {gap} ÷ {wg} 像素。<br>
<b>金属面积</b>　按丝带遮挡后的可见投影计算，以 H0 为 100%。K 组编号旁的百分比表示主翼跨度相对 H0 的比例。</div>
<div><b>《下载（6）》　{data["timestamp"]:.3f} 秒</b>　　原画裁取 {crop_w} × {crop_h} 像素<br>
近似正交视角，俯角 {camera["pitch"]:.1f}°。姿态和透视差异会影响重合程度。</div></footer>
</main></body></html>'''
(work/(tag+'.html')).write_text(html,'utf8')
plan = dict(name='基石少女-V52.6-原画叠图.png',tag=tag,w=round(width*zoom),h=round(height*zoom))
(work/(tag+'.json')).write_text(json.dumps(plan,ensure_ascii=False),'utf8')
print('Prepared',tag,plan['w'],plan['h'])
