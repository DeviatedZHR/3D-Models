"""Rebuild the tabulated record from summary.json. Editorial conclusions live separately."""
from groups import *
from report import KEYS,MODES
from projection import angles
import csv
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
D=json.loads((P/'summary.json').read_bytes())
allData=D['clips'];seat=allData['seat']
assert set(allData)=={c['id']for c in main+extra}
spec=D['spec']['shell']
f=np.load(Q/'Body'/'support.npz')['faces']
e=f[:,[(0,1),(1,2),(2,0)]].reshape(-1,2)
components=connected_components(csr_matrix((np.ones(len(e)),e.T),shape=(spec['vertices'],spec['vertices'])),directed=False,return_labels=False)
ledger=list(csv.DictReader((P/'keyframes.csv').open(encoding='utf-8-sig')))
hand=list(csv.DictReader((P/'hand_depth.csv').open(encoding='utf-8-sig')))
depth={(r['id'],int(r['F'])):r for r in hand}
lines=[]
def add(*s):lines.extend(s)
def section(s):add('','## '+s,'')
def table(title,rows):
    def row(x):return '| '+' | '.join(str(u)for u in x)+' |'
    add(row(title),row(['---']+['---:']*(len(title)-1)))
    for r in rows:add(row(r))
    add('')
def n(x,d=1):
    if d==0:return str(round(float(x)))
    return f'{float(x):.{d}f}'
def ratio(a,b):return n(100*float(a)/float(b),2)
def q(m,k,t='max'):return seat[m]['series'][k][t]
def face(s,i):return s['sumFold'][i]
def key(F,m):return next(r for r in ledger if r['mode']==m and int(r['F'])==F)
add('# V46 整数帧独立几何验收表','',
    '主片 seat 125 帧。六段交叉运动另有 645 帧，其余六段历史运动 541 帧。共 13 条唯一轨道、1,311 组姿态。原始和 V46 覆盖全部轨道，V45 仅计已有真实修正包的九条 857 帧。各轨均为 24 Hz。旧片与新片重复使用的 happy、right 各只算一次。','',
    'Frame F001 对应二进制帧索引 0。所有深度与交线单位为 mm，速度和加速度为 m/s 和 m/s²。主片面积覆盖以像素数为权重合并。几何风险和实际主观可见缺陷应分开判断。')
section('五个指定帧')
table(['帧','组','前上区白裙覆盖','整裤白裙覆盖 %','直露 %','无衬背景像素','内衬在前像素','最大位移','对应对象','白裙 P95','白裙 / 蓝衣薄面','白裙 / 蓝衣 >2 倍边','白裙 / 蓝衣 >150°'],[
    [f'F{F:03d}',m,a['top_whiteUpper850']+'/'+a['top_upper850'],ratio(a['top_white850'],a['top_all850']),ratio(a['top_shown850'],a['top_all850']),a['top_backgroundWithinSupport'],a['top_shownSupport'],n(a['maxMesh'],2),a['peakObject'] if m!='raw'else '—',n(a['white_p95']),a['white_thin']+' / '+a['coat_thin'],a['white_e200']+' / '+a['coat_e200'],a['white_fold150']+' / '+a['coat_fold150']]
    for F in KEYS for m in MODES for a in [key(F,m)]])
add('此处相机为角色正前上方 35°。无衬背景是关闭支撑的反事实检验。内衬在前指若开启支撑可成为最前面的像素，V45 实际未绘制该支撑。每像素投影 9 mm²。薄面指面积低于静置 10% 的三角形。','')
table(['帧','组','白裙总面积比','白裙最大边长比','蓝衣最大边长比','白裙自交线','主衣层间交线','手与主衣','手与腿','腿/贴身层与主衣','支撑有向体积 L'],[
    [f'F{F:03d}',m,n(a['white_areaRatio'],3),n(a['white_edgeMax'],2),n(a['coat_edgeMax'],2),n(a['self946_mm']),n(a['overlap_mm']),n(a['hand_main_mm']),n(float(a['RH849_mm'])+float(a['LH849_mm'])),n(a['body_main_mm']),n(a['shell_litres'],2)] for F in KEYS for m in MODES for a in [key(F,m)]])
p=key(117,'V46')
add(f"F117 右手和 0849 的非共面相交为 {p['RH849_pairs']} 对，线长 {n(p['RH849_mm'],2)}，可见投影 {n(p['RH849_proj'],2)}。手顶点进入腿表面最大估算深度 {n(depth['seat',117]['RH849_mm'],2)}。手对 0850 和左手对 0849 在该帧均无交线。手腿相交几何在三个模式不变，仅随衣料遮挡改变可见性。")
section('主片 125 帧汇总')
table(['组','白裙挡前上区 %','单帧最低 %','白裙挡全裤 %','三片合计 %','直露 %','关内衬直露 %','八视角直露 %','白裙整片不可见视帧数','位移峰值','峰值帧','布料速度峰值','布料加速度峰值'],[
 [m,*[n(s[k],4 if k=='topUpperPct'else 2)for k in ['topUpperPct','topUpperMinPct','topAllPct','topMainPct','topShownPct','topShownNoShellPct','allViewsShownPct']],s['noVisibleWhite'],n(q(m,'maxMesh'),2),q(m,'maxMesh','peakF') if m!='raw'else '—',n(s['velPeak'],2),n(s['accPeak'],2)]for m,s in seat.items()])
table(['组','薄面累计','<1% 累计','反向警报累计','>90° 累计','>150° 累计','白裙 >2 倍边累计','蓝衣 >2 倍边累计','白裙自交线峰值','白裙前后对穿帧','主衣层间交线累计','衣物实体深度峰值'],[
 [m,*s['sumFold'],q(m,'white_e200','sum'),q(m,'coat_e200','sum'),n(q(m,'self946_mm')),q(m,'whiteFrontRear_mm','nonzero'),n(s['groups']['overlap']['intersectionSum']),n(s['depth'],2)]for m,s in seat.items()])
add('累计为各整数帧计数之和，同一面、边或交线可在多个帧重复出现。前后对穿只检查绑定态 z < 1030 mm 且绝对 y 坐标 > 80 mm 的白裙前区对后区，不能据此排除其余部位的自交。','')
table(['组','主组相交帧','主组无遮挡帧','中重帧','重帧','最长中重区间','手与主衣','手与领巾','手与金属','手与腿/贴身层','袖口与主衣','袖身与主衣','袖与领巾','腿/贴身层与主衣','主衣层间'],[
 [m,s['geometry'],s['visible'],s['major'],s['severe'],'–'.join(str(i) for i in s['majorLongest']),*[s['groups'][k]['major']for k in model.NAMES[:9]]] for m,s in seat.items()])
add('表中各组是按 V45 固定历史档位分出的中重风险帧。单帧按组取八方无遮挡交线最大值 ≥12 mm，重档 ≥40 mm，不设本轮通过阈值。主衣层间独列，不计入主组。可见性有射线采样误差，可能计入装配接触。')
section('相机位置对结论的影响')
eyes={m:np.load(P/m/'seat-projection.npz')['data']for m in MODES}
table(['相对方位 / 仰角','raw 直露 %','V45 直露 %','V46 直露 %','F064 V45 %','F064 V46 %','V46 最差单帧 %','最差帧','白裙总投影最小像素','实际可见白裙最小像素'],[
 [f'{ang[0]}° / {ang[1]}°',*[ratio(eyes[m][:,j,3].sum(),eyes[m][:,j,0].sum())for m in MODES],*[ratio(eyes[m][63,j,3],eyes[m][63,j,0])for m in MODES[1:]],n(100*r.max(),2),int(r.argmax())+1,int(v[:,11].min()),int(v[:,12].min())]
 for j,ang in enumerate(angles)for v in [eyes['V46'][:,j]]for r in [v[:,3]/v[:,0]]])
add('直露表示最近不透明三角形属于 0850。安全裤可见不等同于人体裸露。前上区覆盖不能代替低角度覆盖。白裙最小可见像素非零只排除整件完全消失，局部裙片仍可能翻穿。')
section('支撑连续性与关节保护')
add(f"支撑网格有 {spec['vertices']} 顶点、{spec['tri']} 面、{components} 个连通分量。边界边 {spec['boundary']}，非流形边 {spec['nonmanifold']}，有向边冲突 {spec['orientationConflicts']}。绑定态有向体积 {spec['restLitres']:.3f} L，主片取值 {q('V46','shell_litres','min'):.3f} 至 {q('V46','shell_litres'):.3f} L。支撑自身非邻面相交帧 {q('V46','selfSupport_mm','nonzero')}/125，峰值 {q('V46','selfSupport_mm'):.2f} mm。闭合拓扑可与姿态自交同时存在，有向体积不能用作精确解剖体积。","",
    f"逐片比对 156 骨的输入矩阵摘要一致。全部动作所有模式中，0844、0848、0849、0850 的最大顶点位移（相对原始蒙皮）为 {max(s['series']['bodyChange']['max']for g in allData.values()for s in g.values()):.6f} mm。修正层引入的根、腕、手指位置和旋转误差为零。此项仅说明自动修正未改骨架，不证明重定向本身正确。")
section('交叉动作与原九段回归')
table(['轨道','帧数','主风险 raw / V45 / V46','前上区 V46 %','整裤 V46 %','八视角直露 raw / V46 %','V46 薄面累计','V46 >150° 累计','V46 主衣层间中重帧','V46 白裙自交峰值','支撑自交帧','V46 峰位移'],[
 [c['id']+' '+c['label'],s['frames'],' / '.join(str(g[m]['major'])if m in g else '—' for m in MODES),n(s['topUpperPct'],4),n(s['topAllPct'],2),n(g['raw']['allViewsShownPct'],2)+' / '+n(s['allViewsShownPct'],2),face(s,0),face(s,4),s['groups']['overlap']['major'],n(s['series']['self946_mm']['max']),s['series']['selfSupport_mm']['nonzero'],n(s['series']['maxMesh']['max'],2)]
 for c in main+extra for g in [allData[c['id']]]for s in [g['V46']]])
agg=lambda k,m,cs:sum(allData[c['id']][m][k]for c in cs)
add(f"历史九段共 857 帧。原始、V45、V46 的主组中重帧分别为 {agg('major','raw',orig)}、{agg('major','V45',orig)}、{agg('major','V46',orig)}。六段交叉运动 645 帧的原始和 V46 主风险分别为 {agg('major','raw',cross)}、{agg('major','V46',cross)}。交叉片含历史使用记录和两段 IK 合成动作，不用作外部盲测结论。")
section('复查入口')
add('[检测方法](V46口径.md) · [前版档位定义](Protocol.md) · [全部整数帧](frames.csv) · [指定帧](keyframes.csv) · [逐帧八角度](views.csv) · [手与腿深度](hand_depth.csv) · [分组汇总](summary.json) · [交叉轨道](../Check/README.md)','',
'模式 raw 保留支撑层、关闭自动形变。V45 加载旧的同片姿态与碰撞包并关闭支撑。V46 开启支撑和新自动层。这三种均未加专项、表情或闲置增量。计算采用真实网格、离线骨矩阵与整数帧，无屏幕抗锯齿、法线、贴图和透视校正。像素比不可直接当作网页截图面积或逐帧人眼评价。')
(P/'独立验收表.md').write_text('\n'.join(lines)+'\n','utf-8')

