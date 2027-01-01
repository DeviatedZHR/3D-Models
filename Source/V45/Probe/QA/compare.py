"""Additional frozen holdout. Runs only on already-measured data. No generator calls."""
from measure import *
import csv
import numpy as np
import summary as core

modes=('raw','D','E')
def read(mode,c):
    id=c['id']
    d=dict(np.load(P/mode/(id+'.npz')))
    info=d['info']=json.loads(str(d.pop('meta')))
    for f,hash in info['inputSHA'].items():
        source=(M if f.endswith('.bin') else S if f=='character.glb.gz' else P.parent/mode)/f
        assert digest(source)==hash,f
    d['extra']=dict(np.load(P/mode/(id+'-extra.npz')))
    d['extra'].pop('spec')
    assert len(d['hits'])==len(d['extra']['frontRearPairs'])==c['frames']
    return d
def stats(zz):
    pairs={mode:core.analyze([{'raw':z['raw'],'auto':z[mode]} for z in zz])for mode in ['D','E']}
    return {'raw':pairs['D']['raw'],'D':pairs['D']['auto'],'E':pairs['E']['auto']}
def test():
    for mode in modes:
        for row in (P/(mode+'.sha256')).read_text('utf8').splitlines():
            sha,file=row.split('  ',1)
            assert digest(Q.parent/file)==sha,file
    z=[{mode:read(mode,c)for mode in modes}for c in clips]
    for x in z:assert len({x[m]['info']['rigSHA'] for m in modes})==1
    data=dict(total=stats(z),clips={c['id']:dict(**c,**stats([x]))for c,x in zip(clips,z)},
              metadata=[{mode:x[mode]['info']for mode in modes} for x in z])
    (P/'summary.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    core.MODES={m:m for m in modes}
    with (P/'frames.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=None
        for case in z:
            rows=core.pack(case)
            if w is None:
                w=csv.DictWriter(stream,fieldnames=rows[0]);w.writeheader()
            w.writerows(rows)
    with (P/'frames.csv').open('r',encoding='utf-8-sig',newline='')as stream:
        rows=list(csv.DictReader(stream))
        assert len(rows)==3*sum(c['frames']for c in clips)
        for c in clips:
            for m in modes:
                r=[t for t in rows if t['mode']==m and t['id']==c['id']]
                assert list(range(c['frames']))==[int(t['index'])for t in r]
                assert sum(int(t['primary_visible_class'])>=2 for t in r)==data['clips'][c['id']][m]['metrics']['major']['major']
    return data

def write(s):
    out=[]
    ln=out.append
    def table(header,rows):
        ln('| '+' | '.join(header)+' |')
        ln('|'+'|'.join(['---']+['---:']*(len(header)-1))+'|')
        for row in rows:ln('| '+' | '.join(map(str,row))+' |')
        ln('')
    def vals(rows,key,fmt='d'):return ' / '.join(format(m[key],fmt)for m in rows)
    def metrics(x,k='major'):return [x[m]['metrics'][k]for m in modes]
    def trajectory(m):
        return [vals(m,v)for v in ['geom','visible','major','severe']]+[vals(m,'seconds','.2f'),vals(m,'longest'),vals(m,'solid','.1f')]
    def change(r,t):
        return format(1-t/r,'.1%')if r else '—'
    r,d,e=metrics(s['total'])
    ln('# 基石少女 V45 追加验证｜独立窗口 D、E 对比\n')
    ln(f"在追加的 417 帧上，原始、D、E 的主要可见交线分别命中 **{r['major']}、{d['major']}、{e['major']} 帧**。分别以原始为基准，D 的降幅为 {change(r['major'],d['major'])}，E 为 {change(r['major'],e['major'])}。本表独立保留，不能回填或替代首次验证集的 292 → 146 帧。\n")
    ln('三段来自原动作分组预留的窗口。平步是新文件，矮凳另一轮、变速转向分别同源于原验证坐起和开发变速步行的其他时间段，原始帧区间不重叠。后两段只能检验未调试时段，不能证明跨录制、跨演员的泛化。\n')
    ln('下表除总帧数之外均按 **原始 / D / E** 排列。D 使用原冻结求解器，E 为追加实验。几何、可见和主要帧计数来自固定的八方向射线遮挡测试，非逐帧人眼评价。主组任一方向单组投影交线达到 12 mm 计主要，达到 40 mm 计重度。表中时长为累计主要帧数除以 24，持续为单段最长连续主要帧。估深单位为 mm，仅涉及手或腿及贴身层相对衣物网格的可分辨实体估深。详见 [冻结口径](../../QA/Protocol.md)。\n')
    t=s['total']
    rows=[['追加组',t['raw']['n']]+trajectory(metrics(t))]
    for c in s['clips'].values():rows.append([c['label'],c['frames']]+trajectory(metrics(c)))
    table(['动作','总帧','几何','可见','主要','重度','累计 s','持续帧','估深峰'],rows)
    ln('## 按区域核对\n')
    rows=[]
    for key,label in zip(core.names,['主组','辅助组','全部组']+core.CH):
        mm=metrics(t,key)
        rows.append([label]+[vals(mm,v)for v in ['geom','visible','major','severe']]+[vals(mm,'peak','.1f'),vals(mm,'span','.1f')])
    table(['部位','几何','可见','主要','重度','可见线峰 mm','跨面峰 mm'],rows)
    ln('跨面尺度描述相交三角面的局部错位。接触线可见不等于人眼可辨的损伤面积，装配交线可能造成误报，完全埋入而没有交线的情况可能漏报。辅助组按原口径另计，组间重叠不可相加。\n')
    ln('## 形变与动态检查\n')
    rows=[]
    for c in [t,*s['clips'].values()]:
        q=[c[m]['quality']for m in modes]
        name=c.get('label','追加组')
        rows.append([name]+[' / '.join(format(x[k]['max'],'.2f')for x in q)for k in ['dmax','dhand','dvel','dacc']]+[' / '.join(str(x[k]['peak'])for x in q)for k in ['area10','area1','opposite','bend150']])
    table(['动作','最大位移 mm','手部 mm','位移速度 m/s','位移加速度 m/s²','面积 <10%','面积 <1%','反向','邻面 >150°'],rows)
    ln('三模式输入骨矩阵摘要逐动作一致。手部列是两侧腕部以远顶点的额外位移峰值。面积比相对绑定姿态。反向和折角数为单帧峰值，可能含自然衣褶。速度与加速度为衣物修正的段内有限差分峰值，不代表帧率。\n')
    ln('## 证据与复测\n')
    ln('frames.csv 提供 1,251 行逐帧数据，index 从 0 起，F 从 1 起。summary.json 保存各动作、各组及最大可见线的角度和位置索引。三个模式的 sha256 清单均按 V45 本地根目录解析。独立检验与首次使用同一套相交、遮挡、变形和辅助指标代码。进入本文件所在目录，在工程副本中依次执行下列命令。\n')
    ln('~~~powershell\npython measure.py raw D E\npython compare.py\n~~~\n')
    (P/'追加验收.md').write_text('\n'.join(out),'utf8')
    print(out[1])
    for c in s['clips'].values():print(c['label'],*trajectory(metrics(c)))
if __name__=='__main__':write(test())

