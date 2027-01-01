"""Summarize the actual 4-view body-support contribution in the final WebGL framebuffers."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def run():
    t=json.loads((root/'httpvisible.json').read_bytes())
    rows=t['views']
    assert not t['error'] and len(rows)==292
    assert all(sum(r['zones'])==r['changed'] for r in rows)
    labels={c['id']:c['label'] for c in json.loads((root/'../Site/assets/lab/clips.json').read_bytes())}
    labels.update(main='旧主片',turn='旧转身')
    groups={'dev':'开发','holdout':'V45 留出回归','history':'旧片'}
    results={}
    def summary(key,name,rs):
        def peak(field):
            q=max(rs,key=lambda r:r[field])
            return {k:q[k]for k in ['id','frame','yaw','changed','sleeve','cuff','alphaGain','subject','zones']}
        n=len(rs);count=lambda x:sum(r[x]>0 for r in rs)
        v={'n':n,'affected':count('changed'),'sleeve':count('sleeve'),'cuff':count('cuff'),'alphaGain':count('alphaGain'),
           'max':peak('changed'),'peakSleeve':peak('sleeve'),'peakCuff':peak('cuff'),
           'ratio':sum(r['changed'] for r in rs)/sum(r['subject'] for r in rs)}
        results[key]=v
        return '| '+name+' | '+' | '.join(str(x) for x in [n,v['affected'],v['sleeve'],v['cuff'],v['alphaGain'],v['max']['changed'],v['peakSleeve']['sleeve'],v['peakCuff']['cuff']])+' | '+f"{100*v['ratio']:.3f}% |"
    def table():
        return ['| 范围 | 视图 | 有变化 | 手臂 | 袖口段 | 不透明度增加 | 变化峰值 px | 手臂峰值 px | 袖口段峰值 px | 面积比 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    a=table()+[summary('all','全部',rows),summary('front','全部正面',[r for r in rows if r['yaw']==0])]
    for g,label in groups.items():
        subset=[r for r in rows if r['group']==g]
        a.append(summary(g,label,subset));a.append(summary(g+'_front',label+'正面',[r for r in subset if r['yaw']==0]))
    b=table()
    for key,title in labels.items():
        b.append(summary(key,title,[r for r in rows if r['id']==key]))
    peaks=['| 范围 | 总变化最多 | 手臂变化最多 | 袖口段变化最多 |','|---|---|---|---|']
    def desc(q,field):
        if not q[field]:return '0 px'
        f=q['frame'] if q['id'] in ['main','turn'] else q['frame']+1
        return f"{labels[q['id']]} F{f:03d} · {q['yaw']}° · {q[field]} px"
    for key,label in [('all','全部'),('front','全部正面'),*groups.items()]:
        r=results[key]
        peaks.append('| '+' | '.join([label,desc(r['max'],'changed'),desc(r['peakSleeve'],'sleeve'),desc(r['peakCuff'],'cuff')])+' |')
    # Keep the exact framebuffer captures for the worst views, without resampling.
    gallery=[];saved=set()
    out=root/'Exposure'
    for scope,caption in [('front','正面'),('all','全部机位')]:
        for field,tag in [('cuff','袖口段'),('sleeve','手臂'),('changed','全部区域')]:
            key=scope+'_'+field
            rec=t['peaks'][key]
            sig=(rec['id'],rec['frame'],rec['yaw'])
            if sig in saved or not rec[field]:continue
            saved.add(sig)
            prefix='httpvisible'+key
            refs=[]
            for suffix in ['', '_without']:
                pic=root/'Scratch'/(prefix+suffix+'.png')
                f=out/(key+suffix+'.png')
                if pic.exists():
                    out.mkdir(exist_ok=True)
                    f.write_bytes(pic.read_bytes())
                if f.exists():refs.append(f.relative_to(root).as_posix())
            if len(refs)==2:
                gallery.append(f"| {caption} · {tag} | {desc(rec,field)} | [完整画面]({refs[0]}) | [仅停画支撑]({refs[1]}) |")
    front=results['front']
    lines=['# V46 身体支撑的实际画面影响','',
       f"抽查 **{len(rows)} 张视图**。其中正面共 {front['n']} 张，支撑对 {front['affected']} 张的最终颜色或不透明度有影响，袖口对应区域在 {front['cuff']} 张出现差异。观察到支撑并不必然意味着穿模。衣料缝隙被内层覆盖、衣领开口能看到内层或内层穿出衣片，均会改变屏幕像素。应结合交线检测与同帧实拍判断。",'',
       '“正面”指固定机位方位角为 0°，角色在转身时可侧对镜头。所列面积仅对应这些采样画布。','',
       '## 分组结果','',*a,'',
       '分组沿用 V45 的动作清单。视图数按帧和机位组合计数。手臂包含袖口段，均按出现非零变化的视图计数。不透明度增加也按视图计数。面积比为全部变化像素之和除以相同样本角色有效像素之和。各区域峰值未必位于同一时刻。','',
       '## 峰值复核入口','',*peaks,'','新片帧号按验证页从 F001 开始，旧片按历史帧号显示。正面 0°，两侧 90°、270°，背面 180°。','',
       '## 同帧画面','',
       '下表保留各组峰值的原始透明画布。多项峰值落在同一视图时只列一次。对照图仅用于定位哪些像素来自支撑，不是 V45 旧版。','',
       '| 检查区域 | 峰值 | V46 | 诊断对照 |','|---|---|---|---|',*gallery,'',
       '## 分动作结果','',*b,'','## 采样与判定','',
       '- 同一组三维姿态、衣片结果与相机，先绘制完整 V46，再在测试进程中仅关闭新增的支撑绘制。两次均读取 720 × 870 的抗锯齿 WebGL RGBA 画布，取景高 1.91 m，中心高 0.853 m，俯仰 0.025 rad。任何通道差的绝对值超过 2/255 就计变化。支撑开启后 alpha 增加超过 2/255 计增加覆盖。有效像素取完整画面 alpha 大于 2/255。测试不修改或隐藏角色原网格，正常与自动成片始终有支撑。',
       '- 另用同一支撑的顶点程序和深度关系渲染黑底通道与分区 ID，抵消后层和透明遮罩。按差值最大的单通道区分躯干、左右臂、腰胯、左右裤口等。三角形临界带按平面插值标签归类，抗锯齿边缘不一定能唯一归类。',
       f"- 在静置空间把左右臂投影到肩腕轴，按肘骨轴心 {1000*t['armCut']['elbow']:.2f} mm 和宽袖口 Game_0941 的最靠肩侧投影 {1000*t['armCut']['cuff']:.2f} mm 分段。袖口段表示下方手臂支撑对应的静置位置，不等于袖口网格与支撑的三维交集。原始记录 zones 顺序为未分类、躯干、左上臂、右上臂、腰胯、左裤口、右裤口、左袖口段、右袖口段、其余前臂。",
       '- 新片每段含首尾等间隔取 7 帧，使用完整自动修正。旧片取 F719、750、793、844、893、1057、1065、1192、1344、1397 共 10 帧。每帧 4 个角度。此为画面抽样，不代替完整几何统计。逐视图结果在 httpvisible.json 中。',
       '- 重放测试可运行 python -B WebDev/test.py visible，再运行 python -B WebDev/visible_report.py。对应峰值的原画面及仅关闭支撑的对照会在 WebDev/Scratch 下生成。']
    # Keep review notes tied to the actual tested release only.
    import hashlib
    if hashlib.sha256((root/'httpvisible.json').read_bytes()).hexdigest()=='993f7b9336f716e7fe0233853e33c4bff81919cf1d4116f4671fa0ff48c997d6':
        lines += ['','## 正式版画布复看','',
            '- 双手招呼 F001 的正机位能看见上臂内侧的深蓝条。1985 个变化像素中有 1281 个不透明度上升，主要沿肘部到腋下的轮廓。左转行进 F082 的 270° 机位也能看见沿两侧手臂的深蓝条。',
            '- 袖口段峰值出现在右转行进 F041 的 0° 机位，此时角色侧身。该画面支撑影响 255 像素，其中袖口段占 101 像素，未检出不透明度上升。在这一机位，内层影响袖口的颜色，没有形成大块新增轮廓。肩袖接缝仍露出浅色三角区，开关支撑都能看到。',
            '- 矮凳 F084 的正机位可看见裙片下方的深色内层。2366 个变化像素中，腰胯与两腿口合计 1444 个。鞠躬 F056 的背面可见腰胯深蓝色块，肩后也能看到袖内支撑。检查服装覆盖时应同时复看这些区域。']
    (root/'支撑画面影响.md').write_text('\n'.join(lines)+'\n','utf8')
    (root/'visibility.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
    print('\n'.join(a+peaks))
if __name__=='__main__':run()
