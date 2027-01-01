"""Lay out unaltered render frames and selected source samples in fixed-size comparison plates."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parents[1]
(D/'Temp').mkdir(exist_ok=True)
sheets=[]
def plate(tag,name,title,caption,cols,cards,bottom,cell=510):
 w=cell*cols+(cols-1)*16+100
 def card(label,pictures,sub=''):
  rows=[]
  for item in pictures:
   pic,h,scale,cx,cy,*rest=item
   text=rest[0] if rest else ''
   source=('../Review/'+pic+'.webp') if '/'not in pic else '../'+pic
   assert (D/'Temp'/source).is_file(),str(source)
   rows.append(f'<div class="art" style="height:{h}px"><img src="{source}" style="width:{cell*scale}px;left:{cell*(.5-cx*scale)}px;top:{h*.5-cell*scale*cy}px">{("<b>"+text+"</b>") if text else ""}</div>')
  return '<section><div class="label">'+label+'</div>'+''.join(rows)+(f'<div class="sub">{sub}</div>'if sub else '')+'</section>'
 head='''<!doctype html><meta charset=utf-8><style>
 *{box-sizing:border-box}body{background:#f3f6fb;margin:0;padding:0 50px;font:24px "Microsoft YaHei",sans-serif;color:#152c50;overflow:hidden}
 header{height:164px;display:flex;align-items:center;justify-content:space-between;border-top:6px solid #253d73}
 header div{font-size:45px;letter-spacing:1px;font-weight:700}header small{display:block;font-size:23px;font-weight:400;color:#526889;margin-top:9px;letter-spacing:0}
 header strong{letter-spacing:2px;text-align:right;font-size:25px}header span{display:block;color:#6880a4;font-size:18px;letter-spacing:4px;margin-top:7px}
 main{display:grid;gap:16px;grid-template-columns:repeat(COLS,minmax(0,1fr))}
 section{background:white;border-radius:10px;overflow:hidden} .label{height:76px;line-height:76px;padding:0 21px;font-weight:700;font-size:28px}
 em{font:700 26px "Segoe UI";color:#416295;margin-right:16px;letter-spacing:.3px}
 .art{overflow:hidden;border-top:3px solid white;position:relative;background:radial-gradient(ellipse at 50% 30%,#bccada,#96abc3)}
 .art img{position:absolute;height:auto;display:block}.art b{font-size:19px;background:#102848d9;color:white;font-weight:500;left:12px;top:12px;padding:6px 12px;position:absolute;border-radius:4px}
 .sub{height:128px;display:flex;align-items:center;padding:0 22px;line-height:1.55;color:#364e72;font-size:23px}
 .sub img{width:63px;height:96px;object-fit:contain;margin-right:23px}footer{height:87px;display:flex;justify-content:space-between;align-items:center;font-size:21px;color:#4b6384}
 </style>'''.replace('COLS',str(cols))
 desc=f'<header><div>{title}<small>{caption}</small></div><strong>基石少女　V52.4<span>DESIGN STUDY　/　{tag}</span></strong></header>'
 out=head+desc+'<main>'+''.join(card(*c)for c in cards)+'</main><footer><div>'+bottom+'</div><div>G0　·　G2　·　细缎折边　 /　156.36 mm</div></footer>'
 h=164+87+sum(76+sum(pic[1] for pic in c[1])+(128 if len(c)>2 else 0) for c in cards[::cols])+16*(len(cards)//cols-1)
 f=D/'Temp'/(tag+'.html');f.write_text(out,'utf8')
 sheets.append(dict(tag=tag,name='基石少女-V52.4-'+name+'.png',w=w,h=h))
def label(code,title):return f'<em>{code}</em>{title}'
def frame(k,lens,h,cap='',scale=1,cx=.5,cy=None):
 if cy is None:cy={'0':.68382,'35':.68382,'detail':.38}.get(lens,.625)
 return [k+'-'+lens,h,scale,cx,cy,cap]
keys=['H0','H1T3','H2T3','H3T3']
heads=[label(h,d) for h,d in zip(['H0','H1 · T3','H2 · T3','H3 · T3'],['原版对照','清简圆环','立体棱面','综合造型'])]
def row(func):return [(heads[i],func(k))for i,k in enumerate(keys)]
def build(tag):
 if tag=='01':
  plate(tag,'胸扣对照','胸扣与穿带口','自然垂臂　/　上排比较穿衣效果，下排放大星饰、翼尖和内外环。',4,
    row(lambda k:[frame('R'+k,'front',662,'',1.04),frame('R'+k,'detail',392)]),
    'H0 沿用原胸扣和原飘带。H1 至 H3 均配 T3，锁定两翼尖端间距。',520)
 if tag=='02':
  cards=[]
  for i,(nm,line) in enumerate([('圆弧','水滴形上环与圆弧回钩，两侧各收一笔。'),('菱角','菱形开口与折角下钩，两侧用小菱点呼应。'),('融合','保留尖顶和弧形腰线，收窄回钩两端。')],1):
   code='T%d'%i
   cards.append((label('H3 · '+code,nm),[frame('RH3'+code,'front',809,'',1.03)],f'<img src="../Ink/{code}.svg">{line}'))
  plate(tag,'白带纹样','白带纹样与翻折','统一使用 H3 胸扣和同一组白带。下方为未受布料弯曲影响的平面纹样。',3,cards,'浅蓝带独立使用圆弧徽记，内部细线按《下载（8）》的可见部分重绘。',626)
 if tag=='03':
  plate(tag,'全身效果','全身比例与视觉重心','上排自然垂臂正面，下排标准 A 字姿态横转 35°。两排均按同一尺度展示。',4,
    row(lambda k:[frame('R'+k,'0',682,'垂臂'),frame('A'+k,'35',682,'A 字')]),
    '观察胸扣与肩宽的比例，以及白带末端、腰侧星饰和浅蓝飘带的相对位置。',510)
 if tag=='04':
  plate(tag,'斜俯视与侧面','穿带与叠层','自然垂臂　/　上排横转 23°、俯角 26°，下排横转 79°、俯角 5°。',4,
    row(lambda k:[frame('R'+k,'tilt',640,'斜俯视'),frame('R'+k,'side',640,'侧面')]),
    '观察穿带口、白带折面、浅蓝带与外衣的前后层次。',512)
 if tag=='05':
  cards=[]
  for n,sec,k,lens,mag,cx,cy,txt in [
   (8,'2.50','H1T1','front',3.30,.479,.61,'以近正面的横向短翼和圆弧回钩确定 H1 和 T1 的轮廓。'),
   (6,'5.48','H2T2','tilt',2.59,.397,1.13,'保留上挑翼尖和纵向棱线。菱形纹样取清晰帧中较有棱角的画法。'),
   (7,'3.23','H3T3','front',8.03,.506,.294,'用坐姿正面核对留白和带尾错落。H3 融合另一段视频中的细棱。')]:
   cards.append((label('视频 '+str(n),'《下载（%d）》'%n),[(f'References/ref{n}.png',624,mag,cx,cy,sec+' s'),frame('R'+k,lens,688,k[:2]+' · '+k[2:],1.29,.485,.62)],txt))
  plate(tag,'视频参照','三段视频与对应候选','上排为原视频画面局部，下排为自然垂臂模型。镜头、动作和光照有差异，仅用于造型比较。',3,cards,'细节按可见轮廓重建。取样画面保留原视频的清晰度差异。',615)
 if tag=='06':
  cards=[]
  for h in '123':
   for t in '123':
    k='H'+h+'T'+t
    cards.append((label(k[:2]+' · '+k[2:],['圆弧','菱角','融合'][int(t)-1]),[frame('R'+k,'front',500,'',1.13,.482,.534)]))
  plate(tag,'九种组合','胸扣与纹样组合','每行固定胸扣，每列固定白带纹样。沿行对比笔形，沿列对比银饰。',3,cards,'所有组合共用同一身体、翻领、缎带几何和浅蓝带徽记。',572)
for k in sys.argv[1:] or ['%02d'%i for i in range(1,7)]:build(k)
(D/'Temp/sheets.json').write_text(json.dumps(sheets,ensure_ascii=False),'utf8')
print(sheets)
