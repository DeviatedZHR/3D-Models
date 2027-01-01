"""Recreate the metric report after the final integer-frame run."""
from summary import *
def produce():
    s=json.loads((P/'summary.json').read_bytes())
    legacy=json.loads((P/'legacy45.json').read_bytes())
    bridge=json.loads((P/'bridge-all.json').read_bytes())
    validation=json.loads((P/'crosscheck.json').read_bytes())
    a,b=[s['holdout'][v]['metrics']['major']for v in MODES]
    h=s['holdout']['auto'];goal=b['change']>=.70
    info=[]
    line=info.append
    def table(cols,rows):
        line('| '+' | '.join(cols)+' |')
        line('|'+'|'.join(['---']+['---:']*(len(cols)-1))+'|')
        for r in rows:line('| '+' | '.join(map(str,r))+' |')
        line('')
    def pair(x,y,fmt='d'):return format(x,fmt)+' → '+format(y,fmt)
    def report_row(t):
        x,y=t['raw']['metrics']['major'],t['auto']['metrics']['major']
        return [pair(x[k],y[k])for k in ['geom','visible','major','severe']]+[pair(x['seconds'],y['seconds'],'.2f'),pair(x['longest'],y['longest']),pair(x['solid'],y['solid'],'.2f')]
    line('# 基石少女 V45 衣物接触与轨迹验收\n')
    line(f"**独立验证集的主要可见交线帧从 {a['major']} 降至 {b['major']}，降幅 {b['change']:.1%}，{'达到' if goal else '未达到'} 70% 的阶段目标。** 统计覆盖 {h['n']} 帧，累计命中时长由 {a['seconds']:.2f} 秒变为 {b['seconds']:.2f} 秒。主组重度帧由 {a['severe']} 变为 {b['severe']}。\n")
    line('这里测量的是真实三角面交线在八个方向上的可见性。装配接触也可能进入统计，完全埋入衣层且无交线时又可能漏报。它能复查可见风险，不能代替逐帧人工判读。请结合 [同帧实渲](Peaks.png) 和 [逐帧复核入口](index.html) 看剩余问题。\n')
    notes=P/'Observations.md'
    if notes.is_file():line(notes.read_text('utf8')+'\n')
    line('## 汇总与连续时长\n')
    line('各表从原始重定向读到通用自动修正。两者都关闭旧片 Fit、逐帧接触表、旧领巾轨迹与专项层。几何帧含任意非共面交线长大于 0.001 mm 的帧。可见帧仅需无遮挡投影长度大于 0。主要帧取主组中任一组单视角合计至少 12 mm，重度帧取至少 40 mm。各集合逐帧取并集，同帧多次相交只计一次。持续帧数取同一段动作内最长连续主要帧。\n')
    rows=[]
    for key,label in SPLITS.items():
        rows.append([label,s[key]['raw']['n']]+report_row(s[key]))
        for c in s['clips'].values():
            if c['split']==key:rows.append([c['label'],c['frames']]+report_row(c))
    table(['动作','总帧','几何','可见','主要','重度','主要累计 s','最长持续帧','估深峰值 mm'],rows)
    line('## 分组与严重程度\n')
    line('以下每一行单独合并。辅助三组同样保留所有帧，但只在辅助和全组统计中出现。可见投影长度小于 12 mm 计为轻度，12 至不足 40 mm 为中度，40 mm 起为重度。线长和深度以毫米计。\n')
    for split,label in SPLITS.items():
        line('### '+label+'\n')
        A0,A1=[s[split][m]['metrics']for m in MODES]
        rows=[]
        for k,name in zip(names,['主组并集','辅助组并集','全部组并集']+CH):
            r,t=A0[k],A1[k]
            depth=pair(r['solid'],t['solid'],'.2f')if k in ['major','all','hand_main','hand_scarf','hand_metal','body_main']else '—'
            rows.append([name]+[pair(r[q],t[q]) for q in ['geom','visible','light','medium','severe','major']]+[pair(r['peak'],t['peak'],'.1f'),depth])
        table(['部位','几何','可见','轻度','中度','重度','主要','可见线峰值','实体估深峰值'],rows)
        line(f"主组逐帧最大可见线取平均，{pair(A0['major']['mean'],A1['major']['mean'],'.2f')} mm。主组命中三角面对总数 {pair(A0['major']['pairs'],A1['major']['pairs'])}。局部跨面尺度峰值 {pair(A0['major']['span'],A1['major']['span'],'.2f')} mm。\n")
    line('衣物顶点在对应完整手或腿及贴身层网格中，正负三个坐标轴有至少四条射线的穿越次数为奇数，且两对象同帧存在真实交线时，取这些点到相应实体表面的最近距离，再取最大值作为实体估深。手与腿相交只记线，不参与该深度。开口和双层结构会影响奇偶判定，稀疏顶点和薄面可能漏掉深点。没有封闭实体参照的衣层不强行给出体积穿深，改以三角面局部跨面尺度描述。定义见 [冻结口径](Protocol.md)。\n')
    line('## 动作和布料连续性\n')
    line(f"同一批 {sum(c['frames'] for c in s['clips'].values())} 个整数帧通过网站的实际 JavaScript 模块和独立 Python 解析器复核。逐动作的压缩网页轨道与重定向二进制逐字节一致。原始和自动模式间 156 骨矩阵最大元素差为 {max(i['maxJointMatrixDifference']for i in bridge.values()):.2g}，手腕和手指所在 0844、0848 网格的额外最大位移为 {max(i['maxHandDeltaMM']for i in bridge.values()):.4f} mm。包含根骨。这里只测两种模式间的误差，不能推导相对真人原始骨架的重定向误差为零。\n")
    line(f"网页和验收解析器之间，骨矩阵平移最大差 {max(i['maxIndependentPositionDiffMM']for i in bridge.values()):.3g} mm，旋转矩阵最大元素差 {max(i['maxIndependentRotationDiff']for i in bridge.values()):.3g}，姿态与碰撞层合计位移最大差 {max(i['maxIndependentResponseDiffMM']for i in bridge.values()):.3g} mm。这是着色器输入数据检查，GPU 浮点舍入和显示像素可有微小差异。\n")
    rows=[]
    for k,v in SPLITS.items():
        for mode,title in MODES.items():
            q=s[k][mode]['quality']
            rows.append([v+' · '+title]+[format(q[a][b],'.2f') for a,b in [('dmax','max'),('vel','max'),('acc','max'),('dvel','p95'),('dvel','max'),('dacc','p95'),('dacc','max')]])
    table(['集合','修正峰 mm','衣速峰','衣加速度峰','修正速度 P95','修正速度峰','修正加速度 P95','修正加速度峰'],rows)
    line('速度单位为 m/s，加速度单位为 m/s²。衣速包含相机跟随前的全局根运动。修正峰取全部接收位移的顶点，其余动态量针对 0938–0942、0944、0946–0950 布料。每帧先取顶点最大值，再统计全组峰值和 P95。按各段 24 fps 作单步差分，段首缺历史项补 0。修正差分可以暴露突然变化，峰值本身不能证明或否定高频抖动。\n')
    rows=[]
    for k,v in SPLITS.items():
        for mode,title in MODES.items():
            q=s[k][mode]['quality']
            rows.append([v+' · '+title]+[str(q[y]['frames'])+' / '+str(q[y]['peak'])for y in ['area10','area1','opposite','bend90','bend150']]+[q['supplement']['frontRearFrames']])
    table(['集合','面积 <10%','面积 <1%','反向警报','折角 >90°','折角 >150°','0946 前后相交帧'],rows)
    line(f"斜线左侧为命中帧数，右侧为单帧最大面数或邻面对数。监测 {s['metadata'][0]['raw']['tri']:,} 张非零面积布料三角面及 {s['metadata'][0]['raw']['adj']:,} 对静置夹角小于 15° 的邻面。面积比相对绑定姿态。反向警报用静置法线经顶点骨骼加权旋转之后，与当前三角法线点积为负作为判断，可能包含自然翻折。0946 另取绑定高度低于 1030 mm，前后方向离身体中心各超过 80 mm 的 {s['spec']['front']} 张前片和 {s['spec']['rear']} 张后片查相交，未覆盖全部自碰撞。\n")
    rows=[]
    for k,v in SPLITS.items():
        for mode,title in MODES.items():
            q=s[k][mode]['quality'];d=q['supplement']
            rows.append([v+' · '+title,format(d['shoulderP99']['max'],'.2f'),format(d['armpitMinP1'],'.1%')]+[format(d['mount'+str(m)]['max'],'.1f') for m in (951,952,953,957)])
    table(['集合','肩部伸长比','腋下面积比','0951 距离变化','0952','0953','0957'],rows)
    line('肩部取袖身 1205 mm 以上三角面、长度大于 1 mm 的边，列出帧内边长比 P99 的全段峰值。腋下取该区域中横向绝对值小于 179 mm、低于 1280 mm 且原面积大于 0.1 mm² 的三角面，列出帧内面积比 P1 的全段最低值。用于筛查拉伸和塌陷。\n')
    line('金属件与最近静置衣片顶点相距不超过 8 mm 的定位点，逐帧检查原配对间距变化绝对值，列出 P95 的峰值，单位 mm。0951 仅 6 个定位点，需结合画面。细链和衣片可以滑动，距离变化也包括正常相对运动。原始数据另列边长变化，无法仅据此认定珠链脱离或刚性饰品穿入。\n')
    rows=[]
    for c in s['clips'].values():
        q=c['auto']['quality'];sl=q['slip']
        rows.append([c['label'],format(q['sole_min_mm'],'.1f'),q['scrape']]+[format(sl[x],'.1f')if x in sl else '—' for x in ['mean','p95','max']])
    table(['片段','足底最低 mm','低于 −10 mm 帧','近地水平位移均值','P95','峰值'],rows)
    line('每侧鞋底 0962、0964 相邻两帧中均低于或等于地面以上 15 mm 的同一顶点，取水平移动量最大值，按有效脚帧统计，单位 mm/帧。包括脚尖滚动及离地过渡，属于脚滑线索。未使用力板接触真值，也没有测量分段人体质量，不能据根运动保留就宣称重心稳定性通过。\n')
    line('## 离线求解开销\n')
    groups={'skin_features':'蒙皮与特征','pose':'解析姿态','palm_pressure':'手与衣片','thigh_support':'腿部支撑','layer_recovery':'层间恢复','sleeve_support':'长袖与袖口','hair_hood':'发梢与兜帽','scarf':'领巾','attachments':'饰件','encode':'打包'}
    perf={}
    for split in SPLITS:
        clips=[c for c in s['clips'].values() if c['split']==split]
        logs=[json.loads((P.parent/'Engine'/(c['id']+'.json')).read_bytes()) for c in clips]
        assert all(row['sha256']==bridge[row['id']]['sha256'] for row in logs)
        n=sum(row['frames'] for row in logs)
        perf[split]={key:sum(row['offline_ms_per_frame'].get(key,0.)*row['frames'] for row in logs)/n for key in groups}
        perf[split]['total']=1000*sum(row['seconds']for row in logs)/n
    table(['步骤','开发集 ms/帧','独立集 ms/帧'],[[title,*[format(perf[k][key],'.2f')for k in SPLITS]]for key,title in list(groups.items())+[('total','整段构建含 I/O')]])
    line('取最终动作包各段构建日志，以段内帧数加权。各步含当前进程的编译、缓存和并行负载影响。整段还包括特征保存和其他未拆分工作。网页按需读取位移包，不在浏览器内全量重算。浏览器的 CPU、GPU 及帧间隔另见网页实测记录。\n')
    line('## 可复测性\n')
    d=np.array([[t[k]for k in ['audit','blender']]for t in validation.values()])
    line(f"Blender BVHTree 对开发集每段抽一帧，总计 {d.shape[0]*d.shape[2]} 项对象组交叉复核。有无相交判定相同 {int(((d[:,0]>0)==(d[:,1]>0)).sum())} 项，每项相交三角对数最大差 {int(abs(d[:,0]-d[:,1]).max())}。极短交线门槛和浮点精度会影响临界计数。\n")
    line(f"V44 兼容路径核对 701–1276、1301–1397，{legacy['identical']}/{legacy['tested']} 帧的骨矩阵、Fit 和面部位移、旧接触位移及法线增量摘要一致。静态网格与九项材质、表面、光羽数据一致性为 {'通过'if legacy['pass'] else '存在差异'}。覆盖旧输入与解码，不等于多人交互流程或所有设备像素级相等。\n")
    line('本目录下的 frames.csv 同时列出从 0 起的 index 和网页、视频采用的 F001 起帧号。逐帧主组列、各组的三角对数、无遮挡投影线长、跨面尺度、实体估深和网格质量数据均可筛选。summary.json 保存分组、峰值动作及角度、动作和解码数据指纹。raw 和 auto 目录保存原始数组，views 的最后一维依次为线长和 x、y、z 加权和，坐标单位 mm。NPZ 可用 NumPy 读取。\n')
    line('在工程副本内进入 QA 目录，使用 Python 3.12、NumPy、SciPy、Numba、Node 24。下列命令读取既有网页数据重算指标。复测前请保留原证据，命令会写出同名测试结果。旧版摘要直接读取 legacy44.json。crosscheck.py 可另以 Python 执行后再以 Blender 后台执行，peaks.py 使用本机 Edge 和 PowerShell 7。\n')
    line('~~~powershell')
    for k in MODES:
        for a0 in SPLITS:
            line('python run.py '+k+' '+a0)
            line('python supplement.py '+k+' '+a0)
    for cmd in ['node legacy.mjs','python concordance.py','python summary.py','python dashboard.py','python peaks.py','python report.py']:line(cmd)
    line('~~~')
    (P/'验收.md').write_text('\n'.join(info)+'\n','utf8')
if __name__=='__main__':produce()

