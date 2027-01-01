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
    names={'V44':'V44 历史专项','raw':'原始','auto':'自动','live':'原速自动播放'}
    summary={};tables=[];details=[]
    table=['| 模式 | 绘制次数 | FPS | P95 | P99 | CPU | GPU | 姿态 | 碰撞 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for mode,seq in group.items():
        out=summary[mode]={}
        out['all']=rollup(seq);tables.append(row(names[mode],out['all']))
        if mode=='V44':continue
        for split,tag in [('dev','开发'),('holdout','独立')]:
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
    tests={k:len(read(k+'.json')['tests']) for k in ['httplab','filelab','httpindex','fileindex','httpmascot','filemascot','httplabExtra']}
    assert not any(read(k+'.json')['error']for k in tests)
    lines=['# V45 网页性能与交互复测','',
     f"本机以 24 Hz 动作原速连续插值，平均 **{live['fps']:.1f} FPS**，P95 / P99 帧间隔 **{live['p95']:.2f} / {live['p99']:.2f} ms**。同一批动作逐帧测量时，自动模式的平均 CPU 提交耗时比原始模式变化 {auto['CPU']-raw['CPU']:+.2f} ms。结果受窗口、驱动、其他进程和显示刷新率限制，不能直接推及手机或公网加载。",'',
     '## 浏览器与方法','',
     f"- {info['perf']['agent']}。{info['perf']['device']}。绘图区 987 × 697，抗锯齿开启，2K 衣料，深色背景，调试层关闭。WebGL 2，Three.js r187。各段采用同一全身镜头。", 
     '- 全部用相同设备运行。V44 项为 V45 保留的旧代码和原始数据在当前浏览器实际绘制 673 帧。动作内容与新录制不同，只供历史对照。相同动作的开销差请比较原始与自动。',
     '- 每段、每档预热 12 帧，整数帧测试在每个 requestAnimationFrame 回调依次绘制一帧，原始与自动交替先后顺序。原速自动播放按实际时间步进，在相邻动作帧间插值。每组汇总全部回调，FPS 为 1000 除以平均帧间隔，百分位使用向上取整秩。没有裁掉最长耗时。P95、P99、CPU、GPU、姿态和碰撞均为毫秒。',
     f'- CPU 是脚本开始到 GPU 命令提交完成的墙钟耗时。GPU 使用 EXT_disjoint_timer_query_webgl2，取得 {counts}/{totals} 个有效查询。CPU 与 GPU 可能重叠。姿态、碰撞两列只统计浏览器解码后的稀疏位移和法线插值、累加，属于 CPU 耗时的一部分。离线求解耗时另见 Engine 下逐段 JSON。这里没有计入实时布料模拟。',
     f'- HTTP 本地回放直接读取模块，全部动作 gzip 数据共 {mbs:.2f} MiB。各片段网络读取、解压到首帧提交为 {min(loads):.1f}–{max(loads):.1f} ms，平均 {mean(loads):.1f} ms，可能命中缓存。计时不含在稳态帧率内。文件协议版按需读取等价脚本数据。','',
     '## 分组统计','',*table,*tables,'','## 自动模式逐动作统计','',*table,*details,'',
     '## 回归和缓存','',
     f"- 展厅 HTTP / 本地文件各 {tests['httpindex']} / {tests['fileindex']} 项，伙伴各 {tests['httpmascot']} / {tests['filemascot']} 项，验证页各 {tests['httplab']} / {tests['filelab']} 项，全部断言通过。检查了透明区点击、拖动、追视、口型、表情、眨眼、动作队列、图层开关、历史轨道隔离、骨骼不被服装改写及切换首尾。完整断言与原始样本在同目录 JSON。",
     '- 新动作没有人工专项层。专用内存单元测试向临时缓冲区叠加已知数值并清除，未创建任何正式专项数据。逐段切换检查首帧与切换前骨骼和衣物缓冲完全相同，0.5 秒过渡结束后与无缓存重新定位同帧一致。该检查不能证明过渡路径每个时刻都无穿插。',
     f"- 以新的 ID 从同一后退片段独立重建后，轨道、姿态层、碰撞层和胶囊数据四个压缩包逐字节吻合，额外页面通过 {tests['httplabExtra']} 项断言。该重建验证可复现性，不增加独立样本数。"]
    (root/'performance.json').write_text(json.dumps({'summary':summary,'browser':info,'tests':tests},ensure_ascii=False,indent=2),'utf8')
    (root/'网页性能与交互复测.md').write_text('\n'.join(lines)+'\n','utf8')
    print('\n'.join(tables),counts,totals)
if __name__=='__main__':report()
