"""Assemble sheet layouts from verified Blender frames. Run parts_plate.ps1."""
from pathlib import Path
import sys, json, hashlib
root=Path(__file__).resolve().parents[1]
temp=root/'Temp'
test='preview' in sys.argv
src=temp/'parts-preview' if test else root/'Parts'
manifest=json.loads((temp/'parts-preview.json' if test else root/'Audit/parts.json').read_text('utf-8'))
project=json.loads((temp/'trial.json' if test else root/'Audit/build.json').read_text('utf-8'))
assert manifest['sha256']==project['sha256']
blend=(temp if test else root/'Blender')/manifest['blend']
assert manifest['sha256']==hashlib.sha256(blend.read_bytes()).hexdigest()
codes='H0 R2 C1 C2 C3 D1 D2 D3'.split()
names={c:project['scenes']['R'+c].split(' / ')[1].split(' ',1)[1] for c in codes}
pick=project['pick']
angles=['正视','右前','右侧','右后','背视','左后','左侧','左前']
assert len(manifest['cases'])==len(codes)
jobs=[]
used=set()
hashes=set()
camera={}
def img(c,v):
    pp=src/f'{c}-{v}.webp'
    data=manifest['cases'][c]['images'][str(v)]
    frame=pp.read_bytes()
    assert data['sha256']==hashlib.sha256(frame).hexdigest() and data['min_margin_ratio']>.01
    assert (data['ortho_mm']==470 if v=='explode'else data['ortho_mm']==190)
    view=str(v).removeprefix('gray')
    assert data['camera']==camera.setdefault(view,data['camera'])
    assert frame[:4]==b'RIFF' and frame[8:16]==b'WEBPVP8X' and frame[20]&16
    assert len(frame)==8+int.from_bytes(frame[4:8],'little')
    if not test:
        dims=tuple(int.from_bytes(frame[i:i+3],'little')+1 for i in (24,27))
        assert dims==((2400,1000) if v=='explode'else (864,864))
    hashes.add(data['sha256'])
    used.add(pp)
    return f'<img src="{pp.as_uri()}" alt="{c} {v}">'
css="""*{box-sizing:border-box;margin:0}body{font:30px "Microsoft YaHei",sans-serif;background:#f2f6fa;color:#192f4b;-webkit-font-smoothing:antialiased}
header{display:flex;align-items:center;justify-content:space-between;color:white;background:#112b49;padding:0 60px;height:214px;border-top:9px solid #1b9d9e}
header p{font-size:31px;color:#bbd0e5;letter-spacing:1px}
header b{margin-right:32px;letter-spacing:3px;color:#76dfd7;font-size:33px}
h1{font-size:68px;line-height:1.43;letter-spacing:3px}
header aside{font-size:32px;line-height:1.7;color:#eef6ff;text-align:right}
header aside em{font-style:normal;color:#a1eee7}
footer,.between{height:120px;display:flex;align-items:center;justify-content:space-between;padding:0 54px;color:#445a73;font-size:30px;white-space:nowrap}
footer b,.between b{font-size:32px;color:#193856}
.rule{display:flex;gap:22px;align-items:center;white-space:nowrap;font:600 30px "Segoe UI",sans-serif}
.rule i{height:18px;border:solid currentColor;border-width:0 4px 4px}
img{display:block}
.strip{display:grid;grid-template-columns:220px repeat(8,380px);margin:0 40px}
.th{display:flex;align-items:center;gap:22px;justify-content:center;height:92px;font-weight:bold;color:#2e465f;font-size:32px}
.th small{color:#4a6785;font:600 32px "Segoe UI"}
.strip .thumb{height:380px;background:#d9e3ee;position:relative}
.strip .thumb:nth-child(2n){background:#dfe8f1}
.strip .thumb:after,.plate:after{content:"";position:absolute;inset:0;border:2px solid #f3f7fc;pointer-events:none}
.strip .thumb img{width:100%;height:100%}
.label{border:2px solid #f3f7fc;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;font-size:34px;font-weight:600;letter-spacing:1px}
.label strong{font:700 68px "Segoe UI";line-height:1}
.label.ref,.ref .small{background:#344d6c;color:white}
.label.arc,.arc .small{background:#136e70;color:white}
.label.cast,.cast .small{background:#374d95;color:white}
.spl{margin:0 50px;background:#dce6f0;height:1000px;position:relative;overflow:hidden}
.spl img{position:absolute;top:-69px;left:0;width:2400px;height:1000px}
.spl .tag{position:absolute;text-align:center;bottom:31px;transform:translateX(-50%);font-size:31px;font-weight:600;line-height:1.7;white-space:nowrap}
.spl .tag span{display:block;font:700 27px/54px 'Segoe UI';margin:0 auto 11px;background:#164d68;color:#fff;border-radius:50%;height:54px;width:54px}
.spl .tag:before{content:"";position:absolute;bottom:100%;left:50%;transform:translateX(-50%);width:3px;height:var(--lead);background:#5d8098}
.spl .minor{position:absolute;top:39px;left:54px;font-size:32px;font-weight:bold;color:#32526c}
.spl .minor b{color:#126467}
.between{height:130px}
.between b{font-size:44px}
.pairs{display:grid;grid-template-columns:1190px 1190px;gap:18px 20px;margin:0 50px}
.plate{height:755px;background:#8399b5;position:relative;overflow:hidden}
.plate:before{content:"";position:absolute;left:735px;top:102px;width:402px;height:642px;
 background:linear-gradient(90deg,transparent 200px,#f3f9ff77 200px,#f3f9ff77 202px,transparent 202px),
 repeating-linear-gradient(90deg,#f4f8ff30 0px 2px,transparent 2px 40px),
 repeating-linear-gradient(0deg,#f4f8ff30 0px 2px,transparent 2px 40px)}
.plate>div{height:77px;background:#e1eaf3;display:flex;align-items:center}
.plate .small{display:block;width:120px;text-align:center;height:77px;font:700 42px/77px "Segoe UI"}
.plate h3{font-weight:700;font-size:33px;margin-left:28px}
.plate .smalltext{margin-left:auto;padding:0 30px;color:#4d6781;font:600 28px "Microsoft YaHei"}
.plate img{position:absolute;width:760px;height:760px;top:42px;left:-11px}
.plate img:last-of-type{left:555px}
.plate:after{border:2px solid #d5e0ec}"""
def ruler(width):
    return f'<span class="rule"><i style="width:{width}px"></i>50 mm</span>'
def sheet(slug,title,w,h,desc,body,foot):
    tag='parts-'+slug
    html=f'''<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><style>{css}</style>
    <body><header><section><p><b>V52.8</b>基石少女　/　胸扣结构研究</p><h1>{title}</h1></section>
    <aside>{desc}</aside></header>{body}<footer>{foot}</footer></body></html>'''
    (temp/(tag+'.html')).write_text(html,'utf-8')
    jobs.append(dict(name=f'基石少女-V52.8-{title}.png',tag=tag,w=w,h=h))
def category(c):return 'arc'if c[0]=='C'else'cast'if c[0]=='D'else'ref'
grid='<main class="strip"><div class="th">版本</div>'
for a,name in enumerate(angles):grid+=f'<div class="th">{name}<small>{a*45}°</small></div>'
for c in codes:
    grid+=f'<div class="label {category(c)}"><strong>{c}</strong>{names[c]}</div>'
    for a in range(0,360,45):grid+='<div class="thumb">'+img(c,a)+'</div>'
grid+='</main>'
sheet('angles','胸扣八向',3340,3466,'统一校正 43.6° 佩戴倾角后环拍，左右以正视画面为准。<br><em>保持相同正交比例和灯光，星冠的投影高度随弧度变化。</em>',grid,
      f'<span><b>H0 / R2　对照</b>　　　　C 组调整上半部弧度　　　　D 组沿用 {pick} 弧度，比较浮雕厚度</span><span>隐藏服装与丝带，保留各自的穿带环及背部结构。</span>'+ruler(100))
spl='<section class="spl">'+img('D2','explode')+'<div class="minor"><b>D2</b>　背面　→　正面</div>'
for i,(x,y,label) in enumerate([(308,400,'固定片与托梁'),(744,94,'靛蓝衬底、下耳与金钩'),(1210,160,'双槽主环与带环底座'),(1664,290,'星冠与左右翼'),(2122,122,'H0 穿带环与垂尖')]):
    spl+=f'<div class="tag" style="left:{x}px;--lead:{y}px"><span>0{i+1}</span>{label}</div>'
spl+='</section><section class="between"><b>统一灰模</b><span>左图为正视，右图为 90° 侧视，每格 10 mm。所有部件统一换用哑光材质。</span>'+ruler(200)+'</section><main class="pairs">'
for c in ['H0','R2','C1','D1','C2','D2','C3','D3']:
    group={'ref':'对照','arc':'弧度','cast':pick+' 弧度 · 厚度'}[category(c)]
    spl+=f'<section class="plate {category(c)}"><div><span class="small">{c}</span><h3>{names[c]}</h3><span class="smalltext">{group}</span></div>'+img(c,'gray0')+img(c,'gray90')+'</section>'
spl+='</main>'
sheet('layers','装配与灰模',2500,4538,'D2 拆分为五组，沿厚度方向按 115 mm 步长展开。<br><em>上图展示部件的前后关系，实际间隙见佩戴剖面。</em>',spl,
      '<span><b>读图</b>　统一校正 43.6° 倾角。H0 星片由中央件连接，保留原扣下延片。</span><span>比例尺仅适用于灰模正视与侧视图。</span>')
assert len(used)==len(hashes)==81
(temp/'parts_jobs.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf-8')
print(len(used),'frames verified')
