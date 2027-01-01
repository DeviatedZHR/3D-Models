"""Offline report. No post-processing of source PNGs. Each overlay uses world-space cuts."""
from pathlib import Path
import csv,json,base64,hashlib,struct
import numpy as np
p=Path(__file__).resolve().parent;review=p.parents[1]/'Review';out=review/'garment'
read=lambda f:json.loads(f.read_text('utf8'))
d={k:read(p/f'{k}_stats.json')for k in 'AB'}
refine={k:read(p/f'{k}_tight.json')for k in 'AB'}
cams=read(out/'camera.json');ec=read(out/'camera_extra.json')
assert d['A']['source']==d['B']['source']
cs={k:o['clips']for k,o in d.items()}
span={'A':'701–1276','B':'700–1397'}
groups={'left':'左手和前臂 × 襟裙','right':'右手和前臂 × 襟裙','cuff':'阔口袖筒 × 襟裙','long':'连肩长袖 × 襟裙','leg':'手和前臂 × 双腿、贴身内层及袜身','lower':'腿、贴身内层及袜身 × 襟裙','liner':'白色内袖 × 连肩长袖','tie':'领巾和蓝缎 × 手、阔袖、长袖','metal':'袖扣 × 襟裙及领巾，手袖 × 胸针、斜链及腰扣','decor':'蓝缎 × 开襟及内裙','bodySleeve':'双腿、内层及袜身 × 三种袖','skirtSelf':'白色内裙自交','coatSelf':'外套自交','sideSelf':'侧裙自交','looseSelf':'长袖与阔袖各自的自交','panels':'开襟、内裙、侧裙互交'}
patch={}
def back(k,f):
 a=np.load(p/f'{k}_{f}.npy')
 patch[k+str(f)]={'first_hit_samples':len(a),'backfacing':int((a[:,3]<0).sum()),'backfacing_pct':round(float((a[:,3]<0).mean()*100),3)}
 return patch[k+str(f)]
for k in 'AB':
 for f in ec:back(k,f)
def number(x):
 return ('%.2f'%x).rstrip('0').rstrip('.') if x>=.01 or x==0 else '<0.01'
with (out/'metrics.csv').open('w',encoding='utf-8-sig',newline='') as g:
 w=csv.writer(g);w.writerow(['版本','帧','测项','三角形相交对','腕前15毫米近似区域对数','世界交线总长mm','取景内投影mm','近表面投影估值mm','严格容差投影估值mm'])
 for f in cams:
  for k in 'AB':
   if f not in cs[k]:continue
   for name,st in cs[k][f].items():
    test=refine[k]['clips'][f][name]['front_mm'] if f in ec else ''
    w.writerow([k,f,groups[name],st['pairs'],st['wrist15']if name in ['left','right','leg']else '',round(st['mm'],3),round(st['frame_mm'],3),st['front_mm'],test])
hashes={};b64={}
for path in sorted(out.glob('*.png')):
 b=path.read_bytes();w,h=struct.unpack('>II',b[16:24]);assert w==h==(1024 if 'detail' in path.name else 832)
 hashes[path.name]=hashlib.sha256(b).hexdigest()
 b64[path.name]='data:image/png;base64,'+base64.b64encode(b).decode('ascii')
assert len(hashes)==25
summary=dict(objects=d['A']['source'],group=groups,camera=cams,detail_camera=ec,action_range=span,default_ray_origin_mm=.28,tight_ray_origin_mm=.03,max_projected_step_mm=.72,first_hit_skirt=patch,results=cs,tight={k:z['clips'] for k,z in refine.items()},png_sha256=hashes)
(out/'metrics.json').write_text(json.dumps(summary,indent=1,ensure_ascii=False),'utf8')
colors={'hand':('#ff815b','左、右手和前臂',['left','right','leg']),'sleeve':('#17eee1','袖 × 襟裙',['cuff','long','bodySleeve']),'cloth':('#fbd357','裙层与外套',['panels','lower','decor']),'self':('#e064ea','白裙自交',['skirtSelf'])}
def screen(f,k,zoom):
 x=d[k]['front'][f];layers=''
 for group,(color,label,fields) in colors.items():
  paths=[]
  for field in fields:
   if not x.get(field):continue
   a=np.array(x[field]).reshape((-1,2))
   size=832
   if zoom:
    ca,cb=cams[f],ec[f];up=np.array(ca['up']);axis=np.subtract(ca['position'],ca['target']);axis/=np.linalg.norm(axis)
    rt=np.cross(up,axis)
    offset=np.subtract(ca['target'],cb['target'])@np.stack([rt,-up],1)
    a=((a/ca['height']-.5)*ca['height_m']+offset)/cb['height_m']*cb['height']+.5*cb['height'];size=1024
   a=a.reshape((-1,4))
   paths.extend('M%.2f,%.2fL%.2f,%.2f'%tuple(row)for row in a)
  if paths:layers+=f'<path class="gc-{group}" stroke="{color}" stroke-width="{3.15 if group in ("hand","sleeve") else 1.75}" d="{"".join(paths)}"/>'
 if not layers:return ''
 size=1024 if zoom else 832
 return f'<svg viewBox="0 0 {size} {size}" aria-hidden="true" fill="none" stroke-linecap="round">{layers}</svg>'
def pair(f,zoom=False):
 figs=[]
 for k in 'AB':
  if f not in cs[k]:continue
  file=f'{k}_{int(f):04d}'+('_detail'if zoom else '')+'.png'
  size=1024 if zoom else 832
  tag='A　制作母版'if k=='A'else 'B　游戏运行版'
  figs.append(f'<figure><div class="gc-stage"><img alt="{tag} F{f}" width="{size}" height="{size}" loading="lazy" src="garment/{file}">{screen(f,k,zoom)}</div><figcaption>{tag}　F{f}　·　{size} px</figcaption></figure>')
 checks=''.join(f'<input type="checkbox" id="gc{f}{int(zoom)}{n}" class="gc-{n}"><label for="gc{f}{int(zoom)}{n}"><i style="background:{col}"></i>{label}</label>'for n,(col,label,fields) in colors.items())
 return f'<div class="gc-pair">{checks}<div class="gc-row">{"".join(figs)}</div></div>'
def row(cells,head=False):
 t='th'if head else 'td'
 return '<tr>'+''.join(f'<{t}>{a}</{t}>'for a in cells)+'</tr>'
def table(data):
 return '<div class="gc-clip"><table><thead>'+row(data[0],1)+'</thead><tbody>'+''.join(row(x)for x in data[1:])+'</tbody></table></div>'
def front(k,f,name):return cs[k][f][name]['front_mm']
def fmtval(k,f,name):
 return f"{cs[k][f][name]['pairs']} / {front(k,f,name):.2f}"
def main_table():
 data=[['帧','版本','左手臂 × 襟裙','右手臂 × 襟裙','阔袖 × 襟裙','长袖 × 襟裙','白裙自交']]
 for f in cams:
  for k in 'AB':
   if f not in cs[k]:continue
   data.append(['F'+f,k]+[fmtval(k,f,n)for n in ['left','right','cuff','long','skirtSelf']])
 return table(data)
def diag_table():
 dt=[['帧','版本','左手臂 × 襟裙','右手臂 × 襟裙','阔袖 × 襟裙','首命中白裙采样','背侧占比']]
 for f in ec:
  for k in 'AB':
   x=patch[k+f]
   dt.append(['F'+f,k]+[f"{front(k,f,n):.2f} → {refine[k]['clips'][f][n]['front_mm']:.2f}"for n in ['left','right','cuff']]+[x['first_hit_samples'],f"{x['backfacing_pct']:.2f}%"])
 return table(dt)


review_start="""<section id="garment41" lang="zh-CN">
<style>
#garment41{background:#101825;color:#e8eef7;line-height:1.7;max-width:1440px;font:16px/1.75 "Segoe UI","Microsoft YaHei",sans-serif;margin:auto;padding:clamp(14px,3vw,40px);border-radius:12px}
#garment41 *{box-sizing:border-box}#garment41 h2,#garment41 h3,#garment41 h4{line-height:1.35;color:#f4f6ff}
#garment41 h2{font-size:clamp(24px,3vw,36px);margin:4px 0 16px}
#garment41 h3{font-size:23px;margin:32px 0 15px;border-top:1px solid #41516b;padding-top:21px}
#garment41 p{margin:12px 0 16px;color:#d0dbea}#garment41 strong{color:#fff}#garment41 .gc-intro{color:#9ee0d5;font-weight:600;letter-spacing:1px}
#garment41 figure{margin:0;width:auto;max-width:none}#garment41 figcaption{margin:0;text-align:center;background:#222f43;color:#d7e3f5;padding:9px 2px;font-size:14px}
#garment41 .gc-row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:10px 0 15px}
#garment41 .gc-stage{position:relative;background:#243246}#garment41 .gc-stage img,#garment41 .gc-stage svg{width:100%;height:auto;display:block;margin:0;border:0;box-shadow:none;border-radius:0;max-width:none}
#garment41 .gc-stage svg{position:absolute;inset:0;pointer-events:none}
#garment41 .gc-stage path{display:none}
#garment41 .gc-pair>input.gc-hand:checked~.gc-row .gc-hand,#garment41 .gc-pair>input.gc-sleeve:checked~.gc-row .gc-sleeve,#garment41 .gc-pair>input.gc-cloth:checked~.gc-row .gc-cloth,#garment41 .gc-pair>input.gc-self:checked~.gc-row .gc-self{display:block}
#garment41 .gc-pair>label{cursor:pointer;white-space:nowrap;margin:0 14px 0 1px;font-size:14px;color:#dbe6f4}
#garment41 .gc-pair>input{display:inline-block;width:15px;vertical-align:middle;height:15px;margin:3px 4px 3px 0;accent-color:#8bdbca}
#garment41 label i{display:inline-block;width:10px;height:10px;margin:0 5px 0 2px;border-radius:50%}
#garment41 .gc-pair>input:checked+label{color:white;font-weight:700}
#garment41 .gc-clip{overflow:auto;margin:10px 0 18px}#garment41 table{border-spacing:0;border-collapse:collapse;width:100%;min-width:770px;font-variant-numeric:tabular-nums}
#garment41 table th,#garment41 table td{text-align:right;padding:7px 10px;color:#e9f0ff;font-size:14px;border:0;border-bottom:1px solid #344259;white-space:nowrap;background:transparent}
#garment41 table th{background:#293951;color:#bbefe5}#garment41 tbody tr{background:#152133}#garment41 tbody tr:nth-child(even){background:#1d2b40}
#garment41 summary{font-weight:600;cursor:pointer;color:#ace5de}#garment41 details{border:1px solid #3a4962;border-radius:7px;margin:10px 0;padding:13px 16px;background:#152033}
#garment41 .gc-warn{background:#28293a;padding:10px 15px;border-left:3px solid #ffb363;color:#fbdaae}
@media(max-width:650px){#garment41 .gc-row{grid-template-columns:1fr}}
</style>
<div class="gc-intro">V41　／　衣物接触专项　·　Blender 双工程实测</div>
<h2>起身时的手、袖和前襟</h2>
<p><strong>F1058 的手襟相交在制作母版里已经存在，运行版在同一机位露出更多交线。</strong>F1065 手部逐渐离开，运行版左手与白裙仍有很短的交线。两版在膝上都能看到有硬边的灰色斑块。白裙内层自交和背侧外露值得先处理。</p>
<p>正式 A 制作母版与 B 游戏运行版均以 V40 工程只读重开。10 个可配对时刻采用相同正交机位、比例和灯光设置，另检查 B 的独立片段 F1344。各时刻可单独勾选交线类别，再关闭标线查看原始实渲。图层只作诊断，PNG 保留原样。</p>
"""
explain="""<h3>如何读图与数字</h3>
<p><strong>几何相交</strong>　对两版实际求值后的三角面做包围树筛选和相交线段求解。左、右按角色自身区分，手和前臂是同一部件。襟裙含钴蓝开襟、挂颈内裙、深色侧裙和下摆衬条。另将基础站姿下三角形重心在腕骨局部正 Y 前方超过 15 mm 的区域单列为手部近似值。自交检查剔除共享或重合顶点间距在 0.08 mm 内的面片，相邻、共面和几何缝边仍有漏检可能。</p>
<p><strong>交线叠图</strong>　按相机平面投影分段，步长至多 0.72 mm，从各段中点朝相机偏移 0.28 mm 后测试遮挡。勾选时显示未受前方几何阻挡的线段。放大图按同光轴重新投影。线宽为屏幕辨识而设，不代表实际裂缝宽度。射线将网格视作双面不透明体，不含贴图透明度、毛发透射或像素抗锯齿；相邻薄层、小于容差的遮挡及同一区域的重复交线会产生偏差。裁切范围之外和背面的缺陷需要另选角度。</p>
<p><strong>投影长度</strong>　这是近表面相交风险的估计量，按各段投影累加，重复位置没有合并，不能据此推算穿透深度、受影响面积或物理压力。白裙同一网格包含多层，交线总长可能明显大于裙摆周长。装饰的安装嵌合也可能被计入。三角形密度不同，原始相交对数仅用于追查位置。</p>
<p><strong>渲染</strong>　Blender 5.3.1，Cycles，原场景 Studio 逆光开关统一设为 1，Standard 色彩，关闭运动模糊及合成。常规图 832 × 832、8 采样，手部特写沿同一光轴缩小取景宽度，1024 × 1024、16 采样。启用 OpenImageDenoise，极细阴影与纹理可能受采样数影响。几何诊断用视口依赖图，受渲染细分级别、材质和可见性差异影响。</p>"""
descriptions={
'1':('标准站姿','直接读取场景第 1 帧。所测手袖与襟裙未检出交线，作为静态装配检查。'),
'750':('挥手','两版举手轮廓接近。连肩长袖与开襟仍有内部交线，此机位未测到它们的外露段。'),
'915':('落座前倾','手臂被上身和衣料部分遮挡，两版都有手接触前襟的几何交线。低外露量不能排除背面的相交。'),
'928':('落座调整','左手的交线主要藏在襟裙后面。长袖与开襟的估计外露长度在 B 增加，应同时检查两侧袖根。'),
'1000':('坐稳','双手落在白裙前方，未检出手襟交线。左右长袖压在腰侧，A、B 均有一段明显的衣层相交。'),
'1057':('起身前倾','左手和开襟、右手和内裙产生交线，领巾又遮住部分手指。对比下一帧应同时看衣片与手的位置。'),
'1058':('前襟与掌侧','主要风险集中在蓝衣开襟。画面中央领巾遮住部分手指，另见裙面呈三角形明暗变化。'),
'1065':('手离开膝上','A 未检出手襟相交，B 左手与白色内裙检出 18 对三角形。残差很短，优先检查白裙折角。'),
'1082':('起身转步','右手和内裙在两版仍有内部相交，此机位两版均无对应外露段。留意袖口与腰侧挤压。'),
'1192':('步行','两版此帧未检出手襟相交。B 的角色右侧阔袖与开襟新增 68 对相交面，腿和内裙 5 对，当前机位均未测到外露线。'),
'1344':('独立动作抽检','B 的手袖与襟裙交线明显增加，阔袖与腿、贴身层也有内部相交。衣袖在身体两侧的空间不足，需要单独复测。A 的正式身体 Action 在 F1276 结束，本段没有同动作，未复制末帧做对照。')}
html=review_start
for f in ['1058','1065']:
 html+=f'<h3>F{f}　{descriptions[f][0]}　·　同轴特写</h3>'+pair(f,True)
 if f=='1058':html+='<p>角色右手在画面左侧。右手与钴蓝开襟的近表面交线估值由 42.35 增至 47.31 mm，左手由 11.53 增至 17.20 mm。两边袖口也挤入开襟。先勾选橙色手臂图层，再单独查看青色袖层，可区分碰撞来源。</p>'
 else:html+='<p>白裙由腿部撑起，两手分开。B 左手与挂颈内裙的交线近表面投影约 1.79 mm。紫色图层可检查裙面斑块附近的自交密度，灰斑还可能受到阴影和法线影响。</p>'
html+='<h3>两次深度容差复测</h3><p>同一组交线在遮挡射线起点偏移从 0.28 mm 缩至 0.03 mm 时的投影估值，单位为 mm。F1058 手部信号稳定，阔袖更受紧贴衣层影响。</p>'+diag_table()
html+='<p>另对 1024 像素特写第 305 至 791 行按 2 像素间隔发射首命中射线。只统计最先打到白色挂颈内裙的样本，按几何面朝向判定背侧。背侧出现既可能来自卷边和真实内层，也可能源自折叠翻面，无法直接将比例解释为错误像素占比。</p>'
html+='<h3>同机位逐帧核对</h3><p class="gc-warn">所列 21 个场景时刻中，手及前臂对双腿、贴身安全裤和袜身均未检出三角面交线。这一结果仅覆盖所列抽样，无法排除帧间穿透或封闭网格内的完全包埋。</p>'
for f in cams:
 name,desc=descriptions[f]
 html+=f'<details><summary>F{f}　{name}　·　'+('仅 B'if f=='1344'else 'A / B')+f'</summary><p>{desc}</p>'+pair(f)+'</details>'
html+='<h3>关键部位逐项实测</h3><p>每格为「三角面相交对数 / 当前机位近表面交线投影估值 mm」。左右按角色自身。交线投影为 0 时，内部仍可有接触。各时刻机位会变，横向比较应在同一帧进行。</p>'+main_table()+explain
html+='<h3>给 V42 的建议</h3><p>先在两版共有的坐起动作中检查白裙内外层的翻面和折角，再为开襟接触增设掌侧、袖口分区驱动。用 F1057–1065 邻帧评估解除接触后的回弹，用独立动作 F1344 验证两袖与腰胯的净空。锁定手腕和躯干原始动捕，避免扩大双臂间距。</p></section>'
(review/'garment-links.html').write_text(html,'utf-8-sig')
for name,img in b64.items():
 spec='src="garment/'+name+'"'
 assert html.count(spec)==1
 html=html.replace(spec,'src="'+img+'"')
(review/'garment.html').write_text(html,'utf-8-sig')
print('images',len(b64),'inline',len(html.encode()),'overlay',html.count('<path '),'pairs',html.count('<figure>'))

