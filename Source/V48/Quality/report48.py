"""Create a reproducible Chinese audit from the independently measured result arrays."""
import csv,json,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
Q=P.parent
def read(path):return json.loads((P/path).read_bytes())
def csvdata(path):
 with (P/path).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
D=read('summary.json')
J=D['items'];groups=D['groups'];labels=D['labels']
Topo=read('Final/Auto/topology.json')
fx=read('Depth/effects48.json')
versions=['46','47','48'];both=versions[1:]
files={'47':P/'Baseline','48':P/'Final'}
lines=[]
def out(s=''):lines.extend([s,''])
def title(s):out('## '+s)
def subtitle(s):out('### '+s)
def table(keys,rows):
 h=keys.split('|')
 lines.extend(['| '+' | '.join(h)+' |','|'+'|'.join(['---']+['---:']*(len(h)-1))+'|'])
 for row in rows:
  assert len(row)==len(h),row
  lines.append('| '+' | '.join(str(r) for r in row)+' |')
 lines.append('')
def f(n):return '—'if n is None else ('F%03d'%int(n))
def grade(value,target):return '通过'if value<=target else '未通过'
def percent(num,den):return '%.6f%%'%(100*num/den) if den else '—'
def cloth(v,k='main'):return J[str(v)][k]['cloth']
def body(v,k='all2372'):return J[str(v)][k]['body']
def C(name,col='ge12',version=48,key='main'):return cloth(version,key)[name][col]
def B(name,col='hits',version=48,key='all2372'):return body(version,key)[name][col]
def trace(ver,key):return dict(np.load(files[str(ver)]/'Trace'/(key+'.npz')))
def T(d,item,layer,frame):
 x=d['data'][frame-1,list(d['stages']).index(layer),list(d['idx']).index(item)]
 return dict(zip(d['scores'],x))
def peak(x,keys):
 j=int(np.argmax(x));return f'{x[j]:.2f} / '+f(keys[j])
def pack(counts):return ' / '.join(str(k)for k in counts)
def chg(a,b):return f'{a} → {b}'
def velocity(s):
 if s[0]==0:return '—'
 return f'{f(s[1])}–{f(s[2])} · {s[3]:.2f}s'
with (P/'Depth/direct48.csv').open(encoding='utf-8-sig')as fin:
 R=np.array(list(csv.reader(fin))[1:],float)
assert R.shape==(8*125*3,18)
def metrics(v,j):
 a=R[(R[:,4]==int(v))&((R[:,1]==j)|(j==8))].sum(0)
 return np.array([100*a[6]/a[5],100*a[12]/a[14],100*a[13]/a[14],a[6],a[5]])
Y={v:[metrics(v,j)for j in range(9)]for v in versions}
pos=['正前 0°','前上 35°','前下 −25°','右斜 45°','左斜 −45°','侧 90°','背 180°','后斜下 −140°','合计']
names=dict(hand_main='手与主衣',hand_scarf='手与领巾',hand_metal='手与金属',hand_body='手与腿或裤',cuff_main='袖口与主衣',sleeve_main='袖身与主衣',sleeve_scarf='袖与领巾',body_main='腿或裤与主衣',primary8='八组并集',other7='其余七组并集',overlap='主衣三片之间',sleeve_metal='袖与金属',hair_shoulder='头发与立领或肩衣',support3='辅助三组并集',combined11='全部十一组并集',sleeve_near='肩缝邻区与主衣',sleeve_mid='中段与主衣',sleeve_free='自由段与主衣',skin_near='身体与肩缝邻区',skin_mid='身体与中段',skin_free='身体与自由段',skin_sleeve='身体与袖身',body_socks='身体与袜筒',body_boot='身体与鞋靴',coat_side='0940 与 0944',coat_white='0940 与 0946',side_white='0944 与 0946')
joints=dict(shoulder='胸肩与上臂',forearm='前臂',hip='腰胯',elbow='跨肘',knee='跨膝',five='五组关节并集',hand_leg='手与腿',hand_other='手与其余',leg_pair='双腿',other='剩余自交',whole='全身并集',shorts='裤自身',body_shorts='身体与裤（无手）',hand_shorts='手与裤',pants='身体与裤并集')
top=Topo['body']
plans=[]
for k,n in [('primary8',599),('sleeve_main',232),('other7',609)]:
 plans.append([names[k]+' ≥12 mm',C(k,version=47),C(k),f'≤ {n}',grade(C(k),n)])
for k,n in [('five',161),('hip',0),('elbow',0),('knee',0)]:
 plans.append([joints[k],B(k,version=47),B(k),'< 162' if k=='five'else '0',grade(B(k),n)])
for j,v,th in [(2,'46',9.49),(7,'47',5.19),(8,'47',3.934)]:
 limit=min(Y[v][j][0],th)
 plans.append([pos[j]+'直见率',f"{Y['47'][j][0]:.6f}%",f"{Y['48'][j][0]:.6f}%",f'≤ {limit:.6f}%',grade(Y['48'][j][0],limit)])
out('# V48 多层服饰与接触 · 独立量化验收')
out('此页从运行网格、骨流、量化增量重新计算。几何相交、八向投影风险、材质画面须分开判读。本文只判定前两项和深度覆盖，不将计算机测量当作人眼审片。')
out('[首个可见对象与深度图](首个对象与深度差.html) · [逐帧索引](timeline.csv) · [重点帧](keyframes.csv) · [口径与边界](测量约定.md)')
title('判定一览')
out('衣物指标取原 13 条动作 1,311 帧，关节指标取四组回归共 2,372 帧。裤面覆盖取矮凳完整 125 帧。所有判断先按原值计算再显示小数。覆盖要求同时列出历史原值和委托中给出的上限，主表采用较严的一项。')
table('项目|V47|V48|目标|判定',plans)
out('主八组命中变化 '+chg(C('primary8',version=47),C('primary8'))+' 帧。袖身与主衣变化 '+chg(C('sleeve_main',version=47),C('sleeve_main'))+' 帧。七组并集变化 '+chg(C('other7',version=47),C('other7'))+' 帧。不同组可在同一帧暴露，不能直接相加。')
title('13 条原轨道的风险分布')
out('纯几何命中保留接缝、被遮挡处和装配处。无遮挡长度以八向最大值计，单位为毫米。严重风险从 40 mm 起计，不代表实际可见伤损。')
table('区域|V46 ≥12|V47 ≥12|V48 ≥12|V48 ≥40|V48 >0|V48 几何帧|相交三角对',([name,C(k,version=46),C(k,version=47),C(k),C(k,'ge40'),C(k,'hasView'),C(k,'hits'),C(k,'pairs')]for k,name in list(names.items())[:15]))
out('原组之外也独立计数。肩缝邻区沿绑定肩腕轴小于 67 mm，中段 67 至 250 mm，自由段大于 250 mm。每条交线依袖身三角形归组。已逐帧核对分组和，原几何计数、交线总长度和各方向投影长度均保留。')
table('13 轨附加区域|几何帧 47→48|三角对 47→48|≥12 帧 47→48|≥40 帧 47→48',([name,*[chg(C(k,a,47),C(k,a))for a in ['hits','pairs','ge12','ge40']]]for k,name in list(names.items())[15:]))
out('手与金属、手与腿或裤、袖与领巾的中重风险各增加 12 帧。主衣片间额外增加 43 帧。八组和七组并集下降，不能据此推断各分区都改善。')
out('轻柔步行 84 帧单列。数据取已发布量化运行层。末次贴合前后的工作缓冲与发布量化最多可能相差数个近切三角对。')
table('soft|几何帧 47→48|三角对 47→48|≥12 帧 47→48|≥40 帧 47→48',([names[k],*[chg(C(k,a,47,'soft'),C(k,a,48,'soft'))for a in ['hits','pairs','ge12','ge40']]]for k in ['sleeve_main','sleeve_near','sleeve_mid','sleeve_free','skin_sleeve','skin_near','skin_mid','skin_free']))
title('逐动作风险')
out('原主八组每帧取同一片段内最大的单组无遮挡投影长度。P95 包含零值。最长为该片段内连续 ≥12 mm 的帧段。历史时间线的间隙中断连续计数。所有动作的 33 处分区和 4 个并集均在 [分项统计](layerStats.csv) 里，包含几何交线总长、局部跨面尺度、P95、峰值、最差帧和最长持续。')
rows=[]
for k,name in labels.items():
 c=cloth(48,k);g=c['primary8']
 rows.append([k+' · '+name,J['48'][k]['n'],g['hits'],C('primary8',version=47,key=k)if k in J['47']else'—',g['ge12'],g['ge40'],c['sleeve_main']['ge12'],c['other7']['ge12'],f"{g['visible'][0]:.2f}",f"{g['visible'][1]:.2f} {f(g['visible'][2])}",velocity(g['span12'])])
table('片段|总帧|几何|47 ≥12|48 ≥12|48 ≥40|袖衣 ≥12|七组 ≥12|P95|峰值与帧|最长',rows)
out('原 pivot、腕部试验、过头与跨身引导合成压力都不计入新盲测。两条未用于历版调参的真人录制未具备，独立泛化指标未验证。')

title('坐起覆盖与遮挡归因')
out('同一骨架、相机、3 mm 正方像素、0.1 mm 容差。合计取总分子除以总分母。直见分母为各版自身的裤面投影，后两项的分母统一为 V46 裤面靶区。白裙 0946，主衣 0940、0944、0946。三者均按 V46 / V47 / V48 顺序。')
table('视向|直见 %|固定靶面白裙遮挡 %|固定靶面主衣遮挡 %|V48 直见像素 / 裤面像素',([pos[j],*[pack('%.6f'%Y[v][j][m]for v in versions)for m in range(3)],pack(int(n)for n in Y['48'][j][3:])]for j in range(9)))
table('上限核验|历史原值|按历史原值|委托上限|按委托上限',([pos[j],f"{Y[v][j][0]:.9f}%",grade(Y['48'][j][0],Y[v][j][0]),str(th)+'%',grade(Y['48'][j][0],th)]for j,v,th in [(2,'46',9.49),(7,'47',5.19),(8,'47',3.934)]))
out('前下、后斜下和全视角的直见率差按六组深度场的全部 64 种交换组合分解。下表单位为百分点。正号表示更易直见。上身列含旧支撑 0971 与新版相应身体区域，不能单独当作内衬的因果效应。')
rows=[]
for tag in ['46_47','47_48','46_48']:
 for j in [2,7,8]:
  s=fx[tag][j];z=s['effects']
  assert abs(sum(z.values())-s['change'])<1e-7
  rows.append([tag.replace('_','→'),pos[j],'%+.5f'%s['change'],*['%+.5f'%z[k] for k in ['shorts','leg','upper','white','coat','rest']]])
table('版本|方向|变化|裤型|腿|上身及支撑|白裙|外衣|其他',rows)
first=csvdata('Depth/first48.csv')
old=[r for r in first if r['view']=='2'and r['version']=='46'and r['mask']=='own']
ratio=percent(sum(int(r['px'])for r in old if r['firstID']=='971'),sum(int(r['px'])for r in old))
out(f'旧支撑 0971 在 V46 前下裤面投影内成为第一可见面的像素占 {ratio}。V47 的新身体与支撑结构发生变化，固定旧靶面的主衣遮挡增加和自身裤面直见增加可以同时成立。第一可见对象按精确最近深度取 ID。直见协议另有 0.1 mm 容差，故存在细微计数差异。[首个 ID 全帧统计](Depth/first48.csv) 与 [投影计数](Depth/direct48.csv) 可查每个视角。')
rows=[]
for j in (2,7):
 for v in versions:
  a=R[(R[:,4]==int(v))&(R[:,1]==j)]
  x=100*a[:,6]/a[:,5]
  rows.append([pos[j]+' V'+v,f'{np.percentile(x,95):.4f}%',peak(x,a[:,0]),*[f'{x[i-1]:.4f}%'for i in [5,64,87,88,89,90,117,125]]])
table('方向|帧 P95|峰值 % 与帧|F005|F064|F087|088|089|090|117|125',rows)
out('按最终遮挡对象分解 V48 的前下像素。白裙与主衣的单独靶面遮挡包含被其他层挡住的区域，本表只列最前层。')
rows=[]
for v in versions:
 y=R[(R[:,4]==int(v))&(R[:,1]==2)].sum(0)
 rows.append([f'V{v} 全段',int(y[5]),*[percent(m,y[5])for m in y[6:12]]])
for y in R[(R[:,4]==48)&(R[:,1]==2)]:
 if y[0]in [5,16,64,87,88,89,90,106,107,117,125]:rows.append([f(y[0]),int(y[5]),*[percent(m,y[5])for m in y[6:12]]])
table('正前下|裤面像素|直见|腿|上身及支撑|白裙|蓝衣|其他',rows)
title('连续身体、关节与安全裤')
for key in ['raw','welded']:
 d=top[key]
 out(('原始索引'if key=='raw'else '同位合并')+f"下身体有 {d['vertices']:,} 顶点、{d['triangles']:,} 三角形、{d['components']} 个连通分量。边界边 {d['boundary']}，非流形边 {d['nonmanifold']}，绕向冲突 {d['inconsistent']}。")
out(f"映射手部 {top['mappedHands']['n']} 顶点，最大位置差 {top['mappedHands']['peak_pos_mm']:.7f} mm，权重最大差 {top['mappedHands']['peak_weight']:.3g}。安全裤保留 {Topo['shorts']['raw']['boundary_groups']} 个边界环。逐动作明细见 [身体分项](bodyStats.csv)。")
table('2,372 帧|V47 帧|V48 帧|三角对 47→48|累计交线 mm 47→48',([name,B(k,version=47),B(k),chg(B(k,'pairs',47),B(k,'pairs')),chg('%.2f'%B(k,'sum_mm',47),'%.2f'%B(k,'sum_mm'))]for k,name in joints.items()))
rows=[]
for k in ['main','stress','pivotOnly','legacyOnly','all2372','overhead','wrist','guide',*groups['holdout']]:
 if k in J['48']:
  src=J['48'][k]
  rows.append([k,src['n'],*[src['body'][u]['hits']for u in ['five','whole','shorts','pants','hand_leg']],*[src['cloth'][u]['ge12']for u in ['primary8','other7','sleeve_main','body_socks','body_boot']]])
table('分组|总帧|五组|全身|裤自身|身裤|手腿|八组 ≥12|七组 ≥12|袖衣 ≥12|筒 ≥12|靴 ≥12',rows)
out('上表左侧人体列为纯几何帧。右侧衣物列为无遮挡投影风险帧。绝对交线和局部深度不直接表示可见性。')
rows=[]
for k in ['seat','rise','squat','overhead','legacy','guide',*groups['holdout']]:
 for v in both:
  if k not in J[v]:continue
  d=J[v][k]['shape']
  rows.append([k+' V'+v,*[f"{d[z][0]:.3f} {f(d[z][1])}"for z in ['arm0_cross','arm1_cross','leg0_cross','leg1_cross']],f"{d['body_litres'][0]:.2f}–{d['body_litres'][2]:.2f}",f"{d['body_minAreaRatio'][0]:.6f}",f"{d['body_edgeMax'][2]:.3f}"])
table('关节截面最低比|臂 0|臂 1|腿 0|腿 1|有向升数|最小面比|最大边比',rows)
out('各侧截面取三条参考环中面积相对原环面积最小比。体积和极值可定位高压变形，局部翻折或自交会使有向体积相互抵消。逐帧数据在 [身体与截面](bodyFrames.csv)。')
rows=[]
for k,i in [('rise',140),('overhead',29),('legacy',1174),('legacy',1193)]:
 for v in both:
  if k not in J[v]:continue
  idx=i-701 if k=='legacy'else i-1
  d=dict(np.load(files[v]/'Layers'/(k+'.npz')))
  tr=trace(v,k)
  row=[f'{k} {f(i)} V{v}']
  for u in ['body_socks','body_boot']:
   j=list(d['groups']).index(u)
   row.extend([int(d['geometry'][idx,j,0]),'%.3f'%d['geometry'][idx,j,1],'%.3f'%d['visibility'][idx,j,:,0].max()])
  for a in [959,960]:
   h=T(tr,a,'auto',idx+1);row.extend(['%.3f'%h['correction'],'%.3f'%h['weldGap']])
  rows.append(row)
table('鞋袜定位|筒对数|交线|投影|靴对数|交线|投影|959 补偿|同位差|960 补偿|同位差',rows)

title('分层形变与时序复核')
out('raw 为基础蒙皮，pose 为姿态层，pre 为接触后末次贴合前的工作数据，fit 为袖身单独贴合候选，auto 为最终发布增量。V47 在贴合后发布，V48 另有联合约束。raw、pose、auto 逐点解码运行包，pre、fit 读取保留的求解中间层。未记录的层不填补。')
rows=[]
for v in both:
 d=trace(v,'seat')
 for frame in [106,107]:
  for j,s in enumerate(d['stages']):
   x=d['monitor'][frame-1,j];y=d['monitor'][frame-2,j]
   if not np.isfinite(x).all():continue
   raw=x[:3]-x[3:]
   layer=np.linalg.norm(x[3:])
   lead=np.linalg.norm(x[3:]-d['monitor'][frame-1,1,3:])
   rows.append([f'V{v} {f(frame)}',s,*['%.3f'%a for a in x[3:]],'%.3f'%layer,'%.3f'%lead if j>1 else '—','%.3f'%np.linalg.norm(x[3:]-y[3:]),'%.3f'%np.linalg.norm(x[:3]-y[:3])])
table('0944 局部 1122|层|Δx|Δy|Δz|补偿模|相对姿态距离|补偿帧差|世界位移',rows)
out('单位为毫米。V47 F106 的 268.104 mm 为相对蒙皮的累计补偿。姿态层已达 264.330 mm。F106 至 F107 补偿向量差的模为 10.714 mm。累计量、单次接触改动和时间变化必须分别解读。[V47 全轨 1122](Baseline/Trace/0944-1122.csv) 与 [V48 全轨 1122](Final/Trace/0944-1122.csv) 可复算每段位移向量。')
rows=[]
for v in both:
 d=trace(v,'seat')
 for frame,item in [(16,946),(64,946),(87,940),(87,944),(88,946),(89,946),(90,946),(106,944),(107,944),(107,946),(117,946),(125,946)]:
  for s in (['raw','pose','pre','auto']if (frame,item)in [(87,940),(87,944),(106,944),(107,946)]else['auto']):
   h=T(d,item,s,frame)
   rows.append([f'V{v} {f(frame)} {item:04d}',s,'%.5f'%h['minAreaRatio'],'%.3f'%h['edgeMin'],'%.3f'%h['edgeMax'],int(h['back']),int(h['fold150']),*['%.2f'%h[u]for u in ['correction','deltaStep','delta_d2']]])
table('坐起重点|层|最小面比|最短边比|最长边比|反向警报|折角 >150°|补偿|帧差|二阶差',rows)
out('F087 的 0944 最小面比由 0.00073 上升到 0.09312，但大折角由 0 增至 20。F107 的 0946 最小面比由 0.00826 增至 0.01594，最大边比则由 2.860 增至 4.091，大折角由 21 增至 42。两帧均只能判为部分改善，折叠及拉伸仍有退步。')
out('最短边比和最长边比均取相对静置边长的比值。反向警报依蒙皮参考法线，折角依相邻原平缓面。真实翻面需材质影像核实。相邻帧补偿矢量差与二阶差分逐顶点计算，表中各取该片最大值，不能把极值直接称作肉眼抖动。详细数据见 [矮凳层表](Final/Trace/seat-layers.csv)、[轻柔步行层表](Final/Trace/soft-layers.csv) 和 [逐轨逐件表](garmentStats.csv)。')
rows=[]
for k in ['soft','seat','legacy','wrist','guide',*groups['holdout']]:
 for v in both:
  if k not in J[v]:continue
  d=trace(v,k)
  def find(items,col):
   sub=d['data'][:,-1,:,list(d['scores']).index(col)]
   idx=np.flatnonzero(np.isin(d['idx'],items));block=sub[:,idx]
   t,l=np.unravel_index(block.argmax(),block.shape)
   frame=(701+t if t<576 else 1301+t-576)if k=='legacy'else t+1
   return '%.3f'%block[t,l]+' · %04d '%d['idx'][idx[l]]+f(frame)
  rows.append([f'{k} V{v}',find(range(951,959),'attachment'),find(range(951,959),'weldGap'),find(range(938,947),'weldGap'),find(range(938,947),'delta_d2')])
table('检查对象|饰件锚距变化 mm|饰件同位差 mm|主衣袖同位差 mm|衣袖补偿二阶差 mm',rows)
out('饰件对每个原始连通岛取离关联衣料最近的一对顶点，追踪间距相对静置的变化。活动链段、无明确安装根的饰件也在内。该信号能提示漂移，不能证明所有连接处均保持刚性。历史 Fit 轨道存在同位差时，应另查 UV 拆点、原始形态权重或设计分缝。')
title('法线增量与 Fit 映射')
nrows=csvdata('normalFrames.csv')
out('按最终三角形面积加权重建几何顶点法线，将其同原始几何法线加网页两层法线修正比较。采用与网页相同的有符号 8 位限幅及 1/63 步长，保留退化顶点数。该角度只评价增量一致性，不包含美术法线或光照。每项取每帧每件 P95 的最大值，极值单列。[法线逐帧记录](normalFrames.csv) 含位置与角色部件编号。')
rows=[]
for k in ['seat','soft']:
 for v in both:
  z=[row for row in nrows if row['version']==v and row['clip']==k and row['step']=='collision']
  peakrow=max(z,key=lambda row:float(row['max_deg']))
  rows.append([k+' V'+v,sum(int(u['vertices'])for u in z),sum(int(u['undefined'])for u in z),'%.4f°'%max(float(u['P95_deg'])for u in z),'%.4f°'%float(peakrow['max_deg']),f(peakrow['F'])+' / '+peakrow['object'],sum(int(u['gt5'])for u in z),sum(int(u['gt30'])for u in z)])
table('片段|顶点样本|方向未定义|最差 P95|峰值|帧与对象|>5°|>30°',rows)
out('V48 的坐起白裙在 F014、F028、F029、F073 各有 1 个顶点的误差大于 30°，其中峰值 98.28°。重折叠区域有局部着色风险。')
fit=read('Final/Layers/legacy-fit.json')['fit']
old=sum(bool(j['old_surface'])for j in fit)
empty=sum(not j['old_surface']and not j['vertices']for j in fit)
out(f'V44 历史共有 {len(fit)} 路，其中 {old} 路属于被替换表面，{empty} 路没有顶点，其余 {len(fit)-old-empty} 路有非空顶点映射。原有索引未写入新身体。详见 [逐路清单](Final/Layers/legacy-fit.json)。')
title('数据复核与边界')
web=P/'web-replay.json'
if web.exists():
 b=read('web-replay.json')
 out('逐轨读取最终 Site 的 KFB7、KFD7、衣物增量、动作骨流并核对输入，已验证 '+str(len(b['tracks']))+' 条。人体增量在运行包中的最大单轴舍入误差为 %.7f mm。'%max(max(j['maxAxisRoundoff_mm'].values())for j in b['tracks'].values())+'[运行包对照清单](web-replay.json) 保存哈希与拓扑签名。')
else:out('运行端字节对照尚未完成，未验证。')
out('旧版人体回归取 V47 原始输出，衣物从旧运行包重放并与历史结果核对。新版直接重算所有轨道。所有测量均为整数帧，未覆盖播放中的任意子帧。原有版本的三角形交点、共面重叠、全内含和半透明材质存在测量盲区。')
out('重算顺序与字段详见 [复算说明](复算说明.md)。实际着装画面按项目实渲审片记录另判，未审区间一律未验证。')
(P/'独立验收报告.md').write_text('\n'.join(lines),'utf8')
print(len(lines),'lines',[(r[0],r[2],r[-1])for r in plans])

