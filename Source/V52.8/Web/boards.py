"""Layout only. Browser prints the actual Blender frames and the measured projected outlines."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parents[1];W=D/'Temp'
j=json.loads((D/'Audit/projection.json').read_bytes())
titles=dict(H0='原版',R2='圆角菱形',C1='原版倾角',C2='自然浅弧',C3='低曲率',D1='轻度增厚',D2='原版比例',D3='加强浮雕')
styles="""
*{box-sizing:border-box}body{margin:0;background:#f3f6f9;color:#152747;font-family:"Microsoft YaHei",sans-serif;font-size:28px}
header{display:flex;align-items:center;justify-content:space-between;border-top:10px solid #35adac;padding:0 60px;height:202px;background:#122442;color:white}
h1{font-size:60px;letter-spacing:2px;line-height:1.15;margin:0}header p{font-size:27px;margin:18px 0 0;color:#d2deef}header b{font-size:32px;letter-spacing:3px;color:#85dfd7}
.line{display:grid;gap:15px;margin:0 42px}.lbl{height:104px;display:flex;align-items:center;font-size:32px;font-weight:600}
.lbl b{font-family:Arial;font-size:39px;color:#087875;padding:0 21px}.lbl em{margin-left:auto;color:#556a80;font-weight:400;font-size:23px;padding-right:10px;font-style:normal}
.band{height:76px;display:flex;align-items:center;margin-left:59px;gap:30px}.band b{font-weight:600;font-size:29px}.band span{color:#50647a;font-size:24px}
figure{background:#cad6e2;border-radius:10px;overflow:hidden;margin:0;position:relative}
img,svg{position:absolute;width:100%;height:100%;object-fit:contain;display:block;left:0;top:0}
footer{height:110px;padding:0 54px;color:#344e6e;display:flex;align-items:center;font-size:26px}
figcaption{position:absolute;bottom:14px;right:14px;color:#fff;background:#182c4fdf;padding:6px 18px;border-radius:6px;letter-spacing:.6px;font-size:24px}
"""
items=[]
def head(title,cap,no):
 return f'<!doctype html><meta charset=utf-8><style>{styles}</style><header><div><h1>{title}</h1><p>{cap}</p></div><b>基石少女　/　V52.8　　 {no}</b></header>'
def save(tag,title,html,w,h):
 (W/(tag+'.html')).write_text(html,encoding='utf8')
 items.append(dict(tag=tag,name='基石少女-V52.8-'+title+'.png',w=w,h=h))
def line(arr):
 return f'<div class=line style="grid-template-columns:repeat({len(arr)},1fr)">' + ''.join(arr)+'</div>'
def band(x,y):return f'<div class=band><b>{x}</b><span>{y}</span></div>'
def pic(code,angle,pose='R'):
 path=D/'Review'/(pose+code+'-'+angle+'.webp')
 assert path.exists(),path
 return f'<img src="{path.as_uri()}">'
def label(h,extra=''):
 return f'<div class=lbl><b>{h if h!="H21" else "H2.1"}</b>{titles[h]}<em>{extra}</em></div>'
def grid(title,tag,sub,codes,rows,cols,no,f):
 w=84+cols*len(codes)+15*(len(codes)-1)
 html=head(title,sub,no)+line([label(k)for k in codes])
 ht=202+104+110
 for header,tip,a,p,h in rows:
  ht+=76+h
  html+=band(header,tip)+line([f'<figure style="height:{h}px">'+pic(k,a,p)+f'<figcaption>{k}</figcaption></figure>'for k in codes])
 html+=f'<footer>{f}</footer>'
 save(tag,title,html,w,ht)
if 'overlay' not in sys.argv:
 html=head('胸扣的弧度与厚度','以两翼的跨度为基准，比较 H0 原版、上版 R2 和本次主选 D2。','00')
 html+=line([label(k) for k in ['H0','R2','D2']])
 html+=band('01　近看金属切面','相机俯角 9°，留意星冠中脊、双槽环和翼尖。')
 def tri(a,h):return line([f'<figure style="height:{h}px">'+pic(k,a)+f'<figcaption>{k}</figcaption></figure>' for k in ['H0','R2','D2']])
 html+=tri('detail',608)
 html+=band('02　右侧正投影','观察星尖和白裙之间的留空。三列均为自然垂臂，同一机位、同一尺度。')+tri('r90',1000)
 html+=line([f'<div class=lbl><b>{k}</b>{tilt}°<em>翼厚 {th} mm</em></div>' for k,tilt,th in [('H0','43.6','9.56'),('R2','53.9','5.35'),('D2','49.1','7.84')]])
 html+='<footer>角度为星冠背面相对竖直的后倾角。D2 沿用 R2 的 128.22 mm 跨度，翼厚按 H0 的厚宽比换算。H0 的主翼跨度为 156.36 mm。</footer>'
 save('main','胸扣总览',html,2514,202+104+76+608+76+1000+104+110)
 if 'main' in sys.argv:
  (W/'boards.json').write_text(json.dumps(items,ensure_ascii=False),encoding='utf8');sys.exit(0)
 if 'rest' in sys.argv:items.clear()
 for fit in [True,False]:
  grid('弧度对比' if fit else '厚度对比','fit' if fit else 'form',
       '保持主翼跨度和穿带环位置，比较星冠收直后，后倾角对侧影和领口留白的影响。' if fit else '固定 C2 的冠背、佩戴角度和安装位置。厚度主要加在双翼与主环的正面。',
       ['R2','C1','C2','C3'] if fit else ['C2','D1','D2','D3'],
       [('01　水平正视','翻领开口、内搭留白与两翼位置','front','R',825),('02　右侧 90°','对照星尖、带根、扣背与翻领之间的侧影','r90','R',825),('03　左前 45°','观察星脊转折和穿带环的前伸量','l45','R',825),('04　右前 45°','核对双翼、内缘和银面明暗','r45','R',825),('05　斜俯视','留意外圈的饱满度和衣领叠层','tilt','R',825)],660,'01' if fit else '02',
       '从左至右，星冠背面相对竖直分别后倾 53.9°、43.6°、49.1° 和 37.0°。扣背去倾角后的最大弓高为 2.63、0.36、0.45 和 0.12 mm。' if fit else '从左至右，翼中厚度中位数依次为 5.35、6.53、7.84 和 8.35 mm。D2 对应 H0 按跨度等比例换算的翼厚。')
 for fit in [True,False]:
  grid('弧度组全身' if fit else '厚度组全身','posesC' if fit else 'posesD',
    '同焦段、同画幅。观察各姿态下银饰与白裙、蓝色翻领的整体比例。',['R2','C1','C2','C3'] if fit else ['C2','D1','D2','D3'],
    [('01　自然垂臂','正面','0','R',816),('02　标准 A 字','正面','0','A',816),('03　举臂','前侧 35°','35','U',816),('04　轻前倾','前侧 35°','35','B',816)],596,'04'if fit else '05','四组均为独立静态姿态。举臂沿用上版肩部状态，前倾由躯干骨骼叠加约 10° 实现，未模拟丝带在重力作用下的摆动。')
ref=(D/'References/ref6.png').as_uri()
def under():
 return f'<img style="width:133.333333%;height:224.605263%;left:-3.958333%;top:-124.605263%;object-fit:fill" src="{ref}">'
def ov(k,a):
 im=under() if a!=1 else ''
 if a==2:im+=pic(k,'match').replace('<img ','<img style="opacity:.47" ')
 if a==1:im+=pic(k,'match')
 if a==3:im+=f'<svg viewBox="0 0 1440 1140"><path fill="#3ddccb35" stroke="#50ffe0" stroke-width="4.0" fill-rule="evenodd" d="{j["paths"]["R"+k]}"/></svg>'
 return f'<figure style="height:570px">{im}</figure>'
html=head('原画与投影轮廓','《下载（6）》约 5.483 秒。按蓝翻领两端配准，所有候选共用相机。绿色线条为实际网格可见边界。','03')
html+=line(['<div class=lbl>　'+n+'</div>'for n in ['参考原帧','模型实渲','叠图　47%','可见金属轮廓']])
rows=['H0','R2','C1','C2','C3','D1','D2','D3']
for k in rows:
 p=j['stats']['R'+k]
 html+=band(k+'　'+titles[k],f"主翼 / 翻领　{p['ratio']:.2f}%　　　 白领齿至星尖　{p['white_field_px']:.1f} px　　　 可见金属面积相对 H0　{p['areaVsH0']:.1f}%")
 html+=line([ov(k,a)for a in range(4)])
html+='<footer>原帧估读约 36.7% 和 66 px。角色姿态、镜头透视和领口形状存在差异，未对各版胸扣另行缩放。面积仅在模型之间比较。</footer>'
save('overlay','原画叠图',html,3009,202+104+110+646*len(rows))
if 'rest' in sys.argv:items.pop()
(W/'boards.json').write_text(json.dumps(items,ensure_ascii=False),encoding='utf8')
