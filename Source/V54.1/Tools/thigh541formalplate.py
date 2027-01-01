from thigh541surface import *
from PIL import Image,ImageFont,ImageDraw
result=[]
record=json.loads((T/'thigh541formal.json').read_text())
stamp=record['sha256'][:8]
assert record['frame171']['max_trial_mm']<.0001
for key in ['before','after']:
 a,n,i,xyz=project('formal' if key=='after' else 'before',cam())
 u=norm(np.roll(n,8,axis=0)+np.roll(n,-8,axis=0));angles=np.degrees(np.arccos(np.clip((u*n).sum(2),-1,1)))
 mask=(i>=0)&(np.roll(i,8,axis=0)>=0)&(np.roll(i,-8,axis=0)>=0)
 result.append((a,angles,mask))
use=result[0][2]&result[1][2]
fig=Image.new('RGB',(1430,1530),'#F1F4F7');d=ImageDraw.Draw(fig)
def txt(x,y,t,sz=23,b=False,c='#253D53'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz),fill=c)
def opaque(im):
 im=im.convert('RGBA');o=Image.new('RGBA',im.size,'#DBE4EC');o.alpha_composite(im);return o.convert('RGB')
txt(42,25,'V54.1    /    裙边下方两处细微起伏',41,True)
txt(42,90,'F171     画面左侧大腿     低机位同光源     上两行使用 Blender 求值与渲染',25)
vals=[]
for k,(a,angles,mask) in enumerate(result):
 x=42+680*k
 key=['before','after'][k]
 txt(x,145,['调整前    /    B1','调整后    /    正式回读'][k],30,True,'#126263')
 for j,camname in enumerate(['front','side']):
  im=opaque(Image.open(T/f'thigh541{key}{camname}.webp')).crop((120 if not j else 16,30,765 if not j else 661,330))
  fig.paste(im,(x,205+313*j))
 fig.paste(Image.fromarray(a[258:343,223:414]).resize((645,287),Image.Resampling.LANCZOS),(x,894))
 acc=[]
 for x0,x1 in [(232,267),(331,380)]:
  Y,X=np.mgrid[275:305,x0:x1];q=use[Y,X];v=angles[Y[q],X[q]]
  acc.append(float(np.percentile(v,95)))
  d.rectangle((x+round((x0-223)*645/191),894+round((275-258)*287/85),x+round((x1-223)*645/191),894+round((305-258)*287/85)),outline='#FFED91',width=2)
 vals.append(acc)
 txt(x,1207,'外侧  %.2f°           前侧  %.2f°'%tuple(acc),26,True,'#126263')
txt(42,834,'相同网格的掠射光检查    /    黄框按原图近似机位定位',25,True)
txt(42,1283,'下方角度为黄框内的法线偏差 P95。比较同一像素与上、下各 8 像素的平均法线方向，数值越小，局部过渡越平顺。',21)
txt(42,1330,'本次只调整画面左腿的前外侧。超过 0.0001 mm 的位移共 128 点，最大 0.264 mm，未动膝部、骨架和权重。',21)
txt(42,1377,'前两行是局部渲染。第三行以三角面及顶点法线复算定向检查光，单独显示大腿表面，便于辨认细小变化。',21)
txt(42,1438,f'调整前  74c768fd      调整后  {stamp}      第一、二行沿用同机位验证渲染，第三行按正式回读结果重算。',20,False,'#58718A')
fig.save(T/'thigh541technical-formal.png')
(T/'thigh541angles.json').write_text(json.dumps(dict(sha256=record['sha256'],p95_deg=vals,scope='F171 low front approximate reprojection. Pixels x=[232,267) and [331,380), y=[275,305). Pixel against normalized normal mid-chord ±8 vertical pixels. Both versions must contain all 3 pixels. Isolated mesh. Columns lateral then frontal, rows before and after.'),indent=1))
print(vals)
