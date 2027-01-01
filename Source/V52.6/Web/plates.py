"""Layout the Blender comparisons in the local browser. Original renders remain unchanged."""
from pathlib import Path
import argparse, json
from html import escape

root = Path(__file__).resolve().parents[1]
work = root / 'Temp'
work.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--pick', choices=['K1','K2','K3'], required=True)
parser.add_argument('--draft', action='store_true')
parser.add_argument('--preview', action='store_true')
parser.add_argument('--only', choices=['all','full','size','fit'], default='all')
args = parser.parse_args()
assert not (args.draft and args.preview)
label = '-draft' if args.draft else '-preview' if args.preview else ''
k = args.pick
scale = {'H0':100,'H21':100,'K1':90,'K2':86,'K3':82}
set_sizes = ['H0','H21','K1','K2','K3']
widths = {code:156.3609913*scale[code]/100 for code in set_sizes}
if not args.draft:
    audit = root / 'Audit'
    if (audit / 'build.json').is_file():
        chosen = json.loads((audit / 'build.json').read_bytes())['pick']
        if k!=chosen and args.only != 'size':
            raise ValueError(f'Expected {chosen} as the base of the P series.')
    for source in [audit/'projection.json', work/'scale.json']:
        if not source.is_file():continue
        measures = json.loads(source.read_bytes())['stats']
        widths = {code:measures['R'+code]['width'] for code in set_sizes}
        if any(abs(widths[code]/widths['H0']*100-scale[code])>.01 for code in set_sizes):
            raise ValueError('Measured wing widths disagree with the labels.')
        break
set_fit = ['H21',k,'P1','P2','P3']
set_full = set_sizes+['P1','P2','P3']
fitname = {'H0':'原版','H21':'上版对照','P1':'弧形底座','P2':'胸前曲面','P3':'翻领牵拉'}
dim = {'detail':(1000,760),'0':(816,1116)}
plans = []

def ref(pose,code,view):
    # Draft mode uses the older project only and is always marked on the plate.
    if args.draft:
        folder = root.parent/'V52.5'/'Review'
        code = 'H0' if code == 'H0' else 'H21'
    else:
        folder = root/'Review'
    file = folder / f'{pose}{code}-{view}.webp'
    if not file.is_file() or file.stat().st_size < 10000:
        raise FileNotFoundError(file)
    with file.open('rb') as f:
        hdr = f.read(32)
    assert hdr[:4]==b'RIFF' and hdr[8:12]==b'WEBP',file
    assert int.from_bytes(hdr[4:8],'little')+8==file.stat().st_size,file
    if hdr[12:16]==b'VP8X':
        w,h = [1+int.from_bytes(hdr[j:j+3],'little') for j in (24,27)]
    elif hdr[12:16]==b'VP8 ':
        w,h = [int.from_bytes(hdr[j:j+2],'little') & 16383 for j in (26,28)]
    else:
        raise ValueError(f'Unsupported WebP header {file}')
    wh = dim.get(view,(944,1180))
    if abs(w/h - wh[0]/wh[1])>.002:raise ValueError(f'Unexpected aspect ratio {file}: {w} x {h}')
    return escape(file.resolve().as_uri(),quote=True)

style = """
*{box-sizing:border-box}
html{background:#eef3fa;overflow:hidden}
body{margin:0;color:#172f53;font:32px "Segoe UI","Microsoft YaHei",sans-serif;transform-origin:0 0;font-variant-numeric:tabular-nums}
.banner{height:8px;background:linear-gradient(90deg,#234065 0 23%,#3978a3 23% 50%,#26807e 50% 100%)}
main{padding:0 56px}
header,footer,.line,.lab,.series{display:flex;align-items:center}
header{height:199px;justify-content:space-between}
h1,p{margin:0}
h1{font-size:64px;letter-spacing:2.2px;color:#132b4f}
p{color:#465e7c;font-size:32px;line-height:1.5;letter-spacing:.8px;margin-top:8px}
.series{gap:25px}
.series div{text-align:right}
.series b{font-weight:600;letter-spacing:1.8px;font-size:37px}
.series span{font-size:28px;display:block;margin-top:12px;letter-spacing:2px;color:#5a6d86}
.series strong{border-left:2px solid #a7b8ce;font-size:78px;line-height:1.02;padding-left:25px;color:#284a76;font-weight:500}
.grid{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:8px}
.lab{height:104px;color:white;background:#435977;padding:0 30px;justify-content:space-between;line-height:1;border-radius:12px 12px 0 0}
.lab b{font-size:48px;font-weight:700;color:white}
.lab em{font-style:normal;font-size:31px;line-height:1.22;color:#eef5ff;letter-spacing:.6px}
.lab.hot{background:#23557f}
.lab.proposal{background:#155f66}
.lab.proposal em{color:#e0fcf7}
.lab.full em{font-size:34px}
.line{height:89px;gap:24px}
.line strong{font-size:28px;color:#46688e;letter-spacing:2px}
.line b{font-size:34px;letter-spacing:1px;color:#203e61}
.line span{font-size:30px;color:#486783;letter-spacing:.65px}
.line:after{content:'';flex-grow:1;height:2px;background:#c9d6e6;margin-left:9px}
.art{position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 36%,#d9e5f2 0%,#bccde1 57%,#a5b9d2 100%)}
.art img{display:block;position:absolute;max-width:none;height:auto}
footer{height:104px;color:#45607f;font-size:29px;justify-content:space-between;letter-spacing:.65px}
footer b{font-weight:600;color:#203b60}
"""

def bar(kind,codes):
    content = '<div class="grid">'
    for code in codes:
        typ = 'proposal' if code.startswith('P') else 'hot' if code.startswith('K') else ''
        mark = 'H2.1' if code=='H21' else code
        if kind=='size':
            pct = scale[code]
            info = ('原版' if code=='H0' else '上版' if code=='H21' else f'{pct}%') + f'　{widths[code]:.1f} mm'
        elif kind=='fit':
            info = f'尺寸基准　{scale[k]}%' if code==k else fitname[code]
        else:
            info = f'{scale[code]}%' if code.startswith('K') else fitname[code]
        content+=f'<div class="lab {typ} {kind}"><b>{mark}</b><em>{info}</em></div>'
    return content+'</div>'

def plate(kind,num,cols,name,title,sub,foot,sw,rows):
    if args.only not in [kind,'all']:return
    width = len(cols)*sw + (len(cols)-1)*8 + 112
    height = 8 + 199 + 104 + sum(89+row[-1] for row in rows) + 104
    zoom = min(1440/width,1320/height) if label else 1
    prefix = '排版样张 · 旧版占位　' if args.draft else ''
    h = f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{style}</style><body style="--n:{len(cols)};width:{width}px;transform:scale({zoom})">'
    h+=f'<div class="banner"></div><main><header><div><h1>{prefix}{title}</h1><p>{sub}</p></div>'
    h+=f'<div class="series"><div><b>基石少女　V52.6</b><span>胸扣与丝带　/　{name}</span></div><strong>{num:02}</strong></div></header>'
    h+=bar(kind,cols)
    for row,(pose,view,lab,caption,cx,cy,refwidth,sh) in enumerate(rows,1):
        # Crop in source camera coordinates. Every column uses precisely the same source window.
        w0,h0=dim.get(view,(944,1180))
        s=sw/refwidth
        w=w0*s
        x=sw*.5-cx*s
        y=sh*.5-cy*s
        if min(-x,w+x-sw,-y,h0*s+y-sh)<-.001:raise ValueError(view)
        h+=f'<section><div class="line"><strong>{row:02d}</strong><b>{lab}</b><span>{caption}</span></div><div class="grid">'
        for code in cols:
            url=ref(pose,code,view)
            h+=f'<div class="art" style="height:{sh}px"><img src="{url}" style="width:{w:.5f}px;left:{x:.5f}px;top:{y:.5f}px"></div>'
        h+='</div></section>'
    h+=f'<footer><b>{foot}</b><span>Blender Cycles　/　同排同机位、同尺度</span></footer></main></body></html>'
    tag='plates-'+kind+label
    (work/(tag+'.html')).write_text(h,'utf8')
    plans.append(dict(tag=tag,name=f'基石少女-V52.6-{name}.png',w=round(width*zoom),h=round(height*zoom)))

# Each view uses the nominal camera raster coordinates in V52.5. Adjustments to resolution
# alone preserve the frame because the source window uses a CSS width with height auto.
plate('size',1,set_sizes,'尺寸对比','胸扣大小与领口留白',
      'H0 和 H2.1 保留原貌。K 组沿用 H0 丝带结构与材质，比较三种翼尖跨度。',
      '百分比以原版主翼跨度为基准。正面先看白领留白，再看丝带与蓝色外衣的层次。',720,[
      ('R','front','正面','翻领宽度、白裙露出范围和丝带长度',472,577,938,795),
      ('R','detail','局部微俯 9°','星冠、主环和穿带环',500,380,1000,547),
      ('R','side','近侧 79°','俯角 5°，观察星尖与领口的间隙',436,377,660,582)])
plate('fit',2,set_fit,'贴合对比','胸扣与衣层的贴合',
      f'以 {k} 为尺寸基准。P1 调整支座与曲率，P2 调整身体与衣层曲面，P3 加入翻领牵拉褶皱。',
      '侧视观察轮廓，实际间距请对照纵横剖面。各方案均为自然垂臂静帧。',720,[
      ('R','front','正面','白领与星冠之间的留白、丝带根部和翻领走势',450,394,742,625),
      ('R','r45','斜侧 45°','俯角 4°，观察翼根与翻领的衔接',464,430,725,622),
      ('R','r90','正侧 90°','平视，观察扣背与衣物之间的空间',444,494,775,721)])
plate('full',3,set_full,'全身对比','三种姿态的全身效果',
      f'对照原版、三种尺寸及以 {k} 为基础的三种贴合方案。所有画面使用同一正交尺度。',
      '三组姿态均为静帧，举臂用于观察领口和装饰件在抬臂后的相对位置。',512,[
      ('R','0','自然垂臂','正面，观察饰件在整套服装中的比例',408,558,614,930),
      ('A','0','标准 A 字','正面，比较翻领走势与丝带展开范围',408,558,614,930),
      ('U','0','双臂举高','正面，观察肩部上抬时的领口层次',408,558,614,930)])
(work/('plates'+label+'.json')).write_text(json.dumps(plans,ensure_ascii=False),'utf8')
print('Prepared', ', '.join(p['tag'] for p in plans))
