"""Aggregate unchanged, machine-readable browser measurements."""
import statistics as st, json, math
from pathlib import Path
root=Path(__file__).resolve().parent
def read(file):return json.loads((root/file).read_bytes())
def q(xs,f):
    v=sorted(xs)
    return v[math.ceil(len(v)*f)-1]
def mean(a):return st.mean(a) if a else None
def rollup(seq):
    values=sum([r['samples'] for r in seq],[])
    col=lambda k:[v[k]for v in values if v[k]is not None]
    dt=col(0);cpu=col(1);gpu=sum([r['gpu']for r in seq],[])
    return dict(samples=len(dt),GPU_count=len(gpu),fps=1000/mean(dt),p95=q(dt,.95),p99=q(dt,.99),maximum=max(dt),CPU=mean(cpu),GPU=mean(gpu),pose=mean(col(2)),collision=mean(col(3)),uploaded_bytes=mean(col(4)))
def row(label,r):
    fmt=lambda k:'—' if r[k] is None else f'{r[k]:.2f}'
    return '| '+' | '.join([label,str(r['samples']),fmt('fps'),fmt('p95'),fmt('p99'),fmt('CPU'),fmt('GPU'),fmt('pose'),fmt('collision')])+' |'
def report():
    group={}
    info={}
    for name in ['legacyperf','perf','liveperf']:
        d=read('http'+name+'.json')
        assert not d['error'] and d['dim']==[987,697]
        info[name]={'device':d['stats']['device'],'agent':d['agent'],'AA':d['stats']['antiAlias']}
        for r in d['seq']:
            if r['mode']!='live':assert len(r['samples'])==r['frames']
            assert not r['gl']
            group.setdefault(r['mode'],[]).append(r)
    clips=read('../Site/assets/lab/clips.json');labels={c['id']:c['label'] for c in clips}
    assert len(group['auto'])==len(group['raw'])==len(group['live'])==len(clips)
    names={'V44':'V46 旧片回归','v45':'V45 自动','control':'仅计时 · 暂停支撑绘制','raw':'V46 原始','auto':'V46 自动','live':'V46 原速自动播放'}
    summary={};tables=[];details=[]
    table=['| 模式 | 绘制次数 | FPS | P95 | P99 | CPU | GPU | 姿态 | 碰撞 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for mode,seq in group.items():
        out=summary[mode]={}
        out['all']=rollup(seq);tables.append(row(names[mode],out['all']))
        if mode=='V44':continue
        for split,tag in [('dev','开发'),('holdout','V45 留出回归')]:
            out[split]=rollup([r for r in seq if r['split']==split])
            tables.append(row('　'+tag+' · '+names[mode],out[split]))
        if mode=='auto':
            for r in seq:details.append(row(labels[r['id']],rollup([r])))
    raw=summary['raw']['all'];auto=summary['auto']['all'];live=summary['live']['all']
    counts=sum([x['all']['GPU_count']for x in summary.values()])
    totals=sum([x['all']['samples']for x in summary.values()])
    loads=[r['switchMs'] for r in group['live']]
    files=list((root.parent/'Site/assets/lab').glob('*.gz'))
    mbs=sum(f.stat().st_size for f in files)/1048576
    historical=summary['v45']['all'];control=summary['control']['all']
    body=read('body_receipt.json')
    refsize=sum((root.parent/'Site/assets/v45'/(c['id']+'-'+key+'.gz')).stat().st_size for c in clips for key in (c.get('reference')or[]))/1048576
    tests={k:len(read(k+'.json')['tests']) for k in ['httplab','filelab','httpindex','fileindex','httpmascot','filemascot','httplabExtra']}
    assert not any(read(k+'.json')['error']for k in tests)
    lines=['# V46 网页性能与交互复测','',
     f"本机以 24 Hz 动作原速连续插值，平均 **{live['fps']:.1f} FPS**，P95 / P99 帧间隔 **{live['p95']:.2f} / {live['p99']:.2f} ms**。同一批动作逐帧测量时，自动模式的平均 CPU 提交耗时比原始模式变化 {auto['CPU']-raw['CPU']:+.2f} ms。结果受窗口、驱动、其他进程和显示刷新率限制，不能直接推及手机或公网加载。",'',
     f"V45 与 V46 自动模式用相同 857 帧、相同镜头。V46 的平均 CPU 和 GPU 耗时分别变化 **{auto['CPU']-historical['CPU']:+.2f} ms** 和 **{auto['GPU']-historical['GPU']:+.3f} ms**。新支撑增加 1 个绘制调用、{body['vertices']} 个顶点和 {body['triangles']} 个三角形。额外下载 {body['zipBytes']/1024:.1f} KiB。单独对比 V46 同一解算结果开启与暂停这一次支撑绘制，平均 GPU 耗时差为 {auto['GPU']-control['GPU']:+.3f} ms。此差值含系统调度噪声，较小的负值不能解释为增加网格可加速。",'',
     '## 浏览器与方法','', 
     f"- {info['perf']['agent']}。{info['perf']['device']}。绘图区 987 × 697，抗锯齿开启，2K 衣料，深色背景，调试层关闭。WebGL 2，Three.js r187。各段采用同一全身镜头。开发组与留出回归组沿用 V45 的分组，均不构成 V46 的独立验证。", 
     '- 全部用相同设备运行。旧片回归通过 V46 展厅路径重绘 673 帧历史动作，保留其 Fit 和专项接触数据，并增加支撑。V45 自动模式读取冻结的旧衣片修正，不绘制 V46 支撑。V46 原始模式有支撑但不加衣片修正。单独暂停支撑绘制的一档只用于测开销，不属于任何服装验收结果。',
     '- 每段、每档预热 12 帧，整数帧测试在每个 requestAnimationFrame 回调依次绘制一帧，每段交替正反测试顺序。原速自动播放按实际时间步进，在相邻动作帧间插值。每组汇总全部回调，FPS 为 1000 除以平均帧间隔，百分位使用向上取整秩。没有裁掉最长耗时。P95、P99、CPU、GPU、姿态和碰撞均为毫秒。',
     f'- CPU 是脚本开始到 GPU 命令提交完成的墙钟耗时。GPU 使用 EXT_disjoint_timer_query_webgl2，取得 {counts}/{totals} 个有效查询。CPU 与 GPU 可能重叠。姿态、碰撞两列只统计浏览器解码后的稀疏位移和法线插值、累加，属于 CPU 耗时的一部分。离线求解耗时另见 Engine 下逐段 JSON。这里没有计入实时布料模拟。',
     f'- HTTP 本地回放直接读取模块，V46 动作 gzip 数据共 {mbs:.2f} MiB。为同帧对照额外读取的 V45 数据共 {refsize:.2f} MiB，按片段加载。各片段网络读取、解压到首帧提交为 {min(loads):.1f}–{max(loads):.1f} ms，平均 {mean(loads):.1f} ms，可能命中缓存。计时不含在稳态帧率内。文件协议版按需读取等价脚本数据。','',
     '## 分组统计','',*table,*tables,'','## 自动模式逐动作统计','',*table,*details,'',
     '## 回归和缓存','',
     f"- 展厅 HTTP / 本地文件各 {tests['httpindex']} / {tests['fileindex']} 项，伙伴各 {tests['httpmascot']} / {tests['filemascot']} 项，验证页各 {tests['httplab']} / {tests['filelab']} 项，全部断言通过。检查了透明区点击、拖动、追视、口型、表情、眨眼、动作队列、图层开关、历史轨道隔离、骨骼不被服装改写及切换首尾。完整断言与原始样本在同目录 JSON。",
     '- 新动作没有人工专项层。专用内存单元测试向临时缓冲区叠加已知数值并清除，未创建任何正式专项数据。逐段切换检查首帧与切换前骨骼和衣物缓冲完全相同，0.5 秒过渡结束后与无缓存重新定位同帧一致。该检查不能证明过渡路径每个时刻都无穿插。',
     f"- 以新的 ID 从同一后退片段独立重建后，轨道、姿态层、碰撞层和胶囊数据四个压缩包逐字节吻合，额外页面通过 {tests['httplabExtra']} 项断言。该重建验证可复现性，不增加独立样本数。"]
    if all((root/(k+'.json')).is_file() for k in ['httpcross','filecross']):
        for k in ['httpcross','filecross']:
            d=read(k+'.json')
            assert not d['error']
            tests[k]=len(d['tests'])
        lines.append(f"- 交叉检查四条独立入口通过 HTTP / 本地文件各 {tests['httpcross']} / {tests['filecross']} 项断言，包括与主集隔离、动捕与程序构造标注、图层切换和 WebGL 错误检查。其 454 帧不计入主集性能和可见支撑抽样。")
    (root/'performance.json').write_text(json.dumps({'summary':summary,'browser':info,'tests':tests},ensure_ascii=False,indent=2),'utf8')
    (root/'网页性能与交互复测.md').write_text('\n'.join(lines)+'\n','utf8')
    print('\n'.join(tables),counts,totals)
if __name__=='__main__':report()
