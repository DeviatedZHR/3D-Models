"""One material comparison plate. Inputs are rendered by Blender. No image editing."""
import html,json,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1]
T=D/'Temp';R=D/'Review';A=D/'Audit';T.mkdir(exist_ok=True)
draft='preview' in sys.argv
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
W=2944;main=2832;cols=699;three=936
imgs={}
def photo(k):
 if k in imgs:return imgs[k]
 if k=='finish':
  path=T/'alloy-p2-test.webp' if draft else A/'alloy-p2.webp'
  if not draft and not path.is_file():path=T/'alloy-p2.webp'
  proof=json.loads(path.with_suffix('.json').read_bytes())
  assert proof['image']==sha(path)
  if not draft:assert proof['source']==json.loads((A/'build.json').read_bytes())['sha256']
 else:
  path=R/('R'+k+'-detail.webp')
  if draft and k.startswith(('Q','R')):path=next((q for q in (T/path.name,T/'alloy-p2-test.webp')if q.is_file()))
 h=path.read_bytes()
 assert h[8:12]==b'WEBP' and h[0:4]==b'RIFF' and int.from_bytes(h[4:8],'little')==len(h)-8
 if h[12:16]==b'VP8X':wh=tuple(1+int.from_bytes(h[j:j+3],'little')for j in [24,27])
 elif h[12:16]==b'VP8 ':wh=tuple(int.from_bytes(h[j:j+2],'little')&16383 for j in [26,28])
 else:raise ValueError('WebP header')
 assert wh[0]*760==wh[1]*1000,(k,wh)
 imgs[k]=html.escape(path.as_uri(),quote=True)
 return imgs[k]
def strip(code,title,note):
 return f'<div class="strip"><span>{code}</span><b>{title}</b><strong>{note}</strong><i></i></div>'
def label(t,sub,color):
 return f'<div class="lab {color}"><b>{t}</b><span>{sub}</span></div>'
def crop(k,box,cell,height):
 x,y,w=box
 scale=cell/w
 assert y+height/scale<=760 and x+w<=1000
 return f'<div class="crop" style="height:{height}px"><img src="{photo(k)}" style="width:{scale*1000:.4f}px;left:{-x*scale:.4f}px;top:{-y*scale:.4f}px"></div>'
def row(codes,box,cell,height):
 return f'<div class="row" style="grid-template-columns:repeat({len(codes)},1fr)">'+''.join('<div>'+label(t,info,cl)+crop(k,box,cell,height)+'</div>'for k,t,info,cl in codes)+'</div>'
css="""
*{box-sizing:border-box}
html{overflow:hidden;background:#eef3f9}
body{width:2944px;margin:0;color:#172e4d;font:30px 'Segoe UI','Microsoft YaHei',sans-serif;transform-origin:0 0}
main{padding:0 56px}
header,.lab,.strip,footer{display:flex;align-items:center}
header{height:206px;justify-content:space-between}
h1,h2,p{margin:0}
h1{font-size:64px;letter-spacing:1px}
header p{margin-top:10px;color:#51677f;font-size:31px}
.ver{text-align:right}
.ver b{font-weight:600;letter-spacing:1.5px;font-size:38px}
.ver p{font-size:28px;margin-top:11px}
.strip{height:96px;gap:25px}
.strip b{font-size:39px;letter-spacing:1px}
.strip span{font-size:30px;font-weight:600;letter-spacing:2px;color:#517295}
.strip strong{color:#4b6784;font-size:30px;font-weight:400}
.strip i{display:block;flex-grow:1;background:#c6d3e0;height:2px;margin-left:6px}
.lab{background:#405978;color:white;justify-content:space-between;height:86px;border-radius:10px 10px 0 0;padding:0 26px}
.lab b{font-weight:650;font-size:43px}
.lab span{font-size:30px;color:#f3f8fd}
.lab.new{background:#176168}
.lab.lead{background:#205782}
.row{display:grid;gap:12px}
.crop{position:relative;overflow:hidden;background:#d3e0ed}
.crop img{position:absolute;display:block;max-width:none;height:auto}
.detail{height:64px;display:flex;align-items:center;font-size:28px;color:#556e84;font-weight:500}
.uv{display:grid;grid-template-columns:768px 768px 1fr;gap:20px;height:854px}
.item,.notes{border-radius:12px;padding:0 23px;background:#fff;overflow:hidden}
.item h2,.notes h2{line-height:92px;font-size:36px;font-weight:650;color:#203d5d}
.item .crop{border-radius:5px}
.notes{padding:7px 42px}
.group{padding:20px 0;border-bottom:2px solid #dfe8f1}
.group:last-child{border-bottom:0}
.group b{font-size:36px;font-weight:650;color:#155d65}
.group p{font-size:31px;color:#3b5571;line-height:1.5;margin-top:7px}
.stats{display:flex;justify-content:space-between;padding:8px 0 26px;border-bottom:2px solid #dfe8f1}
.stats b{font-size:57px;color:#164f72;line-height:1.05}
.stats p{color:#58718d;font-size:27px;margin-top:12px}
footer{height:93px;color:#486482;justify-content:space-between;font-size:28px}
"""
control=[('H0','H0','原版银饰',''),('H21','H2.1','星冠与双槽',''),('P2','P2','K3 尺寸',''),('Q2','Q2','调整贴合与银面','lead')]
rings=[('R1','R1','圆环','new'),('R2','R2','圆角菱形环','new'),('R3','R3','圆角方环','new')]
plate='<div style="height:10px;background:linear-gradient(90deg,#243c60 0 25%,#30779f 25% 54%,#218079 54% 100%)"></div><main>'
plate+='<header><div><h1>胸扣的银面与刻线</h1><p>自然垂臂　 /　正交镜头俯视 9°　 /　同排使用相同裁切范围</p></div><div class="ver"><b>基石少女　V52.7</b><p>衣饰研究　  /　  金属细节</p></div></header>'
plate+=strip('01','造型沿革','比较星冠分叉、翼根过渡、穿带环和下耳')
plate+=row(control,(86,13,828),cols,605)
plate+=strip('02','主环轮廓','三版共用新版银面，保留主翼两端的跨度')
plate+=row(rings,(130,64,740),three,755)
plate+=strip('03','局部放大','中间两列使用相同的 P2 几何与相机，仅替换金属表面')
inner=[('H0','H0','原版银饰',''),('P2','P2','上版材质',''),('finish','P2','换用新版材质','lead'),('R2','R2','新版造型与材质','new')]
plate+=row(inner,(316,66,368),cols,519)
plate+='<div class="detail">上排　星冠、分叉与中脊刻线　　　　　　　　　　　　下排　画面左侧的翼尖、主环与凹槽</div>'
plate+='<div class="row" style="grid-template-columns:repeat(4,1fr)">'+''.join(crop(k,(107,149,378),cols,541)for k,t,info,cl in inner)+'</div>'
plate+=strip('04','纹理坐标','金线为原穿带环。两图取完整 0–1 范围，显示实际 UV 网格与取色点。')
uv=next(p for p in (A/'alloy-uv.svg',T/'alloy-uv.svg') if p.exists())
assert uv.stat().st_size>10000
plate+='<div class="uv">'
for x,txt in [(88,'P2　单点取色'),(898,'Q / R　分件展开')]:
 sc=722/694
 plate+=f'<div class="item"><h2>{txt}</h2><div class="crop" style="height:722px"><img src="{uv.as_uri()}" style="width:{1680*sc:.5f}px;left:{-x*sc:.5f}px;top:{-217*sc:.5f}px"></div></div>'
plate+="""
<section class="notes">
<h2>胸扣主体　/　不含穿带环及独立附件</h2>
<div class="stats">
<div><b>7,640</b><p>重新展开的面</p></div>
<div><b>8,849</b><p>展开后独立 UV 坐标</p></div>
<div><b>75.94%</b><p>新增展开覆盖率</p></div>
</div>
<div class="group"><b>外环与星冠</b><p>外环的凹槽、两侧银线和星冠上的折线按新 UV 定位。新展开部分经三角化共 15,396 个三角形，UV 零面积数为 0。</p></div>
<div class="group"><b>折面与倒角</b><p>各折面用冷暖色阶区分，侧棱保留窄亮边。反射粗糙度沿展开方向变化，沿用原有主光和轮廓光。</p></div>
<div class="group"><b>穿带环</b><p>穿带环保留原有 340 个顶点的纹理坐标及银面材质。局部放大的第三列为单独渲染的材质样片，不计入候选版本。</p></div>
</section></div>"""
plate+='<footer><span>Blender Cycles　/　细节镜头　1000 × 760 px</span><span>局部放大仅用于比较细节，形状与服饰比例请结合全景图判断。</span></footer></main>'
height=10+206+96*4+86*3+605+755+519+64+541+854+93
assert W<3000 and height<4500
scale=.391304347826087 if draft else 1
if draft:plate+='<div style="position:absolute;right:44px;top:2px;background:#a35029;color:white;font-size:32px">版式测试 · 含占位图</div>'
else:assert len(set(imgs.values()))==8
doc='<!doctype html><meta charset="utf-8"><style>'+css+'body{transform:scale('+str(scale)+')}</style><body>'+plate+'</body>'
(T/'alloy-sheet.html').write_text(doc,'utf8')
(T/'alloy-layout.json').write_text(json.dumps({'w':round(W*scale),'h':round(height*scale),'preview':draft,'images':imgs}), 'utf8')
print('layout',W,height,len(imgs))
