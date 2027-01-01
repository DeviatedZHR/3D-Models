"""Compose the V52.5 Blender contact sheets. No image resampling or edits on disk."""
from pathlib import Path
import json,sys,argparse
from html import escape

root=Path(__file__).resolve().parents[1]
temp=root/'Temp'
temp.mkdir(exist_ok=True)
ap=argparse.ArgumentParser()
ap.add_argument('--draft',action='store_true',help='Preview only. Missing frames are replaced with explicitly marked placeholders.')
ap.add_argument('--only',choices=('detail','full','all'),default='all')
opts=ap.parse_args()
cols=[('H0','H0','原版'),('H2','H2','上版对照'),('H21','H2.1','本次重建')]
# (pose, camera, main label, secondary label, zoom, center x, center y).
# All three frames in a row have identical cropping and magnification.
details=[
 ('R','detail','正面微俯','俯角 9°',1.,.50,.50),
 ('R','r45','斜侧 45°','俯角 4°',1.22,.458,.369),
 ('R','side','近侧 79°','俯角 5°',1.50,.458,.334)]
fulls=[
 ('R','0','自然垂臂','正面',1.,.5,.5),
 ('A','0','标准 A 字','正面',1.,.5,.5),
 ('U','0','双臂举高','正面',1.,.5,.5)]
style="""
*{box-sizing:border-box}
html{background:#f0f4f9;overflow:hidden}
:root{font-family:"Segoe UI","Microsoft YaHei",sans-serif;color:#132c54}
body{margin:0;padding:0 46px;background:#f0f4f9;transform-origin:top left}
header,.columns,.strip,footer,.col{display:flex;align-items:center}
header{height:171px;justify-content:space-between}
h1{font-size:56px;line-height:1.15;letter-spacing:1.5px;font-weight:700;margin:0 0 12px}
p{font-size:26px;line-height:1.4;color:#415c7e;margin:0;letter-spacing:.55px}
.mark{text-align:right;font-size:35px;font-weight:600;line-height:1;letter-spacing:1px}
.mark b{font-size:34px;letter-spacing:.7px;color:#305c96;padding-left:22px}
.mark small{display:block;color:#647b99;margin-top:17px;font-size:22px;letter-spacing:2.4px}
.columns{gap:6px;height:79px}
.col{background:#314c71;color:#fff;flex:1;justify-content:center;gap:24px;height:100%;font-size:31px;font-weight:500;letter-spacing:1px}
.col b{font-weight:700;font-size:38px;line-height:1}
.col:last-child{background:#143970;color:#fff}
.col:last-child b{color:#fff0c9}
section{margin:0}
.strip{height:66px;gap:21px}
.strip b{font-size:29px;color:#243e63;letter-spacing:.9px;line-height:1}
.strip i{display:block;font-size:23px;line-height:1;color:#516987;font-style:normal;letter-spacing:.5px}
.strip strong{font-size:23px;letter-spacing:1.2px;font-weight:600;color:#4b6b97;line-height:1}
.strip::after{content:'';flex-grow:1;height:1.5px;background:#bfd0e3}
.frames{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.art{overflow:hidden;position:relative;background:radial-gradient(ellipse at 50% 32%,#d3deed 0%,#b8c9de 61%,#a4b9d2 100%)}
img{display:block;position:absolute;height:auto;max-width:none}
footer{height:91px;justify-content:space-between;color:#385274;font-size:25px;letter-spacing:.3px}
footer b{font-weight:600;color:#25466d}
"""
plans=[]
def frame(pose,code,view):
    file=root/'Review'/f'{pose}{code}-{view}.webp'
    if opts.draft and not file.exists():
        possible=[temp/file.name]
        oldpose=pose if pose!='U' else 'A'
        oldcode=code if code=='H0' else 'H2T3'
        oldview=view if view!='r45' else 'left'
        possible.append(root.parent/'V52.4'/'Review'/f'{oldpose}{oldcode}-{oldview}.webp')
        file=next(x for x in possible if x.exists())
    if not file.is_file() or file.stat().st_size<250:
        raise FileNotFoundError(file)
    return escape(file.resolve().as_uri(),quote=True)
def plate(kind,idx,name,title,sub,rows,footer,cell,cellh):
    if opts.only not in ('all',kind): return
    width=cell*3+12+92
    height=171+79+3*(66+cellh)+91
    scale=.44 if opts.draft else 1
    head=f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{style}</style><body style="width:{width}px;transform:scale({scale})">'
    draft='草样占位　' if opts.draft else ''
    head+=f'<header><div><h1>{draft}{title}</h1><p>{sub}</p></div><div class="mark">基石少女<b>V52.5</b><small>胸扣造型研究　/　{idx:02d}</small></div></header>'
    head+='<div class="columns">'+''.join(f'<div class="col"><b>{label}</b>{desc}</div>' for key,label,desc in cols)+'</div>'
    for k,(pose,view,label,subline,zoom,cx,cy) in enumerate(rows,1):
        head+=f'<section><div class="strip"><strong>0{k}</strong><b>{label}</b><i>{subline}</i></div><div class="frames">'
        ratio={'0':1116/816,'detail':.76,'r45':1.25,'side':1.25}[view]
        w=cell*zoom
        x=cell*.5-cx*w
        y=cellh*.5-cy*w*ratio
        assert min(-x,w+x-cell,-y,w*ratio+y-cellh)>-.001
        for code,_,_ in cols:
            path=frame(pose,code,view)
            head+=f'<div class="art" style="height:{cellh}px"><img src="{path}" style="width:{w:.5f}px;left:{x:.5f}px;top:{y:.5f}px"></div>'
        head+='</div></section>'
    head+=f'<footer><div>{footer}</div><b>G0 身材　·　G2 翻领　·　细缎折边</b></footer></body></html>'
    tag='plates-'+kind+('-draft' if opts.draft else '')
    (temp/(tag+'.html')).write_text(head,'utf-8')
    plans.append(dict(tag=tag,name=f'基石少女-V52.5-{name}.png',w=round(width*scale),h=round(height*scale)))
plate('detail',1,'正侧面特写','胸扣与翻领的贴合','自然垂臂，同一行使用相同灯光、机位及裁切。',details,
      '从正面看星芒与穿带环，从侧面看翼尖和领口之间的空隙。',850,646)
plate('full',2,'三姿态全身','三种姿态下的胸扣比例','正交镜头与画面尺度保持一致，横向比较胸扣、飘带和领口。',fulls,
      '举臂为静态姿势对照，手臂与衣袖的动态碰撞仍需另行验证。',816,1116)
(temp/('plates-draft.json' if opts.draft else 'plates.json')).write_text(json.dumps(plans,ensure_ascii=False),'utf-8')
print('Prepared', ', '.join(p['tag'] for p in plans))

