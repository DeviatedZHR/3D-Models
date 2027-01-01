"""Summarise WebGL renders from the actual V48 site. No animation estimates."""
from pathlib import Path
import json, numpy as np, statistics
p=Path(__file__).resolve().parent
def read(k,src=p):
 return json.loads((src/(k+'.json')).read_bytes())
def write(k,data):
 (p/(k+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
def sizes(src):
 d=read('httpindex',src)['stats']
 site=src.parent/'Site'
 q={key:d[key]for key in ['triangles','calls','geometryBytes','textureBytes','textureTransfers','readyMs']}
 q['received']=d['assets']['bytes']+d['textureTransfers']
 for k,rel in [('site','.'),('offline','offline'),('assets','assets')]:
  q[k]=sum(f.stat().st_size for f in (site/rel).rglob('*')if f.is_file())
 return q
d=read('httpindexBaseline47')['stats']
old=read('original47')['size']|{k:d[k]for k in ['triangles','calls','geometryBytes','textureBytes','textureTransfers','readyMs']}
old['received']=d['assets']['bytes']+d['textureTransfers']
size={'V47':old,'V48':sizes(p)}
summary={}
ui={};checkpoints={}
for proto in ['http','file']:
 ui[proto]={}
 for name in ['index','mascot','lab','cross','moves','body']:
  raw=read(proto+name)
  assert not raw['error'] and all(q[1]for q in raw['tests'])
  ui[proto][name]=len(raw['tests'])
perf=read('httpperf');live=read('httpliveperf');archive=read('httplegacyperf')
for x in (perf,live,archive):assert not x['error']and not any(r['disjoint']for r in x['seq'])
n=len(read('asset_checks48')['samples'])
assert len(perf['seq'])==30+2*n and len(live['seq'])==n and archive['fit']==284 and archive['bones']==156
def metric(rows):
 q=np.asarray([t for r in rows for t in r['samples']],float)
 g=np.asarray([t for r in rows for t in r['gpu']])
 dt=q[:,0]
 def avg(x):return round(float(np.mean(x)),4)if len(x)and np.isfinite(x).all() else None
 return dict(clips=len(rows),frames=sum(r['frames']for r in rows),samples=len(q),gpuSamples=len(g),fps=round(float(1000/np.mean(dt)),2),p95=round(float(np.percentile(dt,95)),2),p99=round(float(np.percentile(dt,99)),2),cpu=avg(q[:,1]),pose=avg(q[:,2]),collision=avg(q[:,3]),body=avg(q[:,5])if rows[0]['mode']in ('auto','raw','v47')else None,gpu=avg(g))
def choose(mode,scope='all'):
 records={'live':live,'V44':archive}.get(mode,perf)['seq']
 return [r for r in records if r['mode']==mode and (scope=='all'or scope=='base'and r['split']not in ('blind','wrist','overhead','guide')or scope=='matching'and r['split']in('dev','holdout','cross') or r['id']==scope or r['split']==scope)]
for key,m,t in [('V46 对照 · 13 段','v46','matching'),('V47 同源 · 13 段','v47','matching'),('V48 同源 · 13 段','auto','matching'),('V47 自动 · 17 段','v47','base'),('V48 原始 · 17 段','raw','base'),('V48 自动 · 17 段','auto','base'),('V48 全部轨道','auto','all'),('过头','auto','overhead'),('腕部试验','auto','wrist'),('侧移跨身引导 · 合成','auto','guide'),('矮凳坐起','auto','seat'),('程序关节测试','auto','stress'),('既有小步转体','auto','pivot'),('实时播放 · 17 段','live','base'),('实时播放 · 全部','live','all'),('V44 历史回归','V44','all')]:
 summary[key]=metric(choose(m,t))
if choose('auto','blind'):summary['新录制留出']=metric(choose('auto','blind'))
assert summary['V48 自动 · 17 段']['frames']==1699 and summary['V44 历史回归']['frames']==673
detail={r['id']:dict(v47=metric(choose('v47',r['id']))if choose('v47',r['id'])else None,mode=metric([r]),realtime=metric(choose('live',r['id'])))for r in choose('auto')}
out=dict(device=perf['stats']['device'],agent=perf['agent'],resolution=perf['dim'],antialias=perf['stats']['antiAlias'],sizes=size,summary=summary,detail=detail,ui=ui)
write('performance',out)
fmt=lambda x:'—'if x is None else f'{x:.2f}'
lines=['# 基石少女 V48 · 网页回归与性能','',
 '在 '+out['device']+' 上使用本地 Edge、WebGL 2 与 Three.js r187 测试。画布固定为 987 × 697，关闭录屏缓冲，开启抗锯齿。浏览器窗口隐藏。高帧率只描述这台机器上的渲染回调，不代表终端显示刷新率或动捕采样率。同机同时进行视频编码和回放等验收，调度与解码争用可能影响长尾数据。','',
 '## 帧间隔与耗时','',
 '逐帧测试在每条轨道缓存加载后预热 12 次。每次浏览器动画回调提交一个原始样本，计入等待下一次回调的时间。实时播放则按 24 Hz 动作时钟插值，使用所有收到的动画回调。两种测试均不计网络等待。V47 对照从冻结包恢复同一源骨架的全部旧增量，V46 对照在同版引擎中恢复原身体、内衬、原衣物包和材质，按相同骨骼样本绘制，并承担新版应用的公共逻辑。','',
 '| 轨道 | 源帧 | 提交次数 | FPS | P95 ms | P99 ms | CPU ms | GPU ms | 体表 ms | 衣片姿态 ms | 碰撞 ms |',
 '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for title,d in summary.items():
 lines.append('| '+title+' | '+str(d['frames'])+' | '+str(d['samples'])+' | '+' | '.join(fmt(d[k])for k in ['fps','p95','p99','cpu','gpu','body','pose','collision'])+' |')
lines+=['','CPU 为每次提交墙钟耗时，包含浏览器可能的等待。GPU 使用 EXT_disjoint_timer_query_webgl2 异步计时，两者有重叠。体表统计 CPU 蒙皮、增量叠加后的面积法线重算及缓冲整理。姿态与碰撞列只统计网页稀疏位移与法线散射，不包含离线求解。破折号表示该分项未测。','',
 '## 几何与体积','',
 '| 项目 | V47 | V48 | 差值 |','|---|---:|---:|---:|']
for key,title in [('triangles','全装三角面'),('calls','绘制调用'),('geometryBytes','基础几何缓冲'),('textureBytes','纹理显存估计'),('received','展厅模型及纹理下载'),('site','Site 全目录'),('assets','HTTP 资产'),('offline','离线镜像')]:
 unit=1 if key in ('triangles','calls') else 1048576
 a,b=[v[key]/unit for v in size.values()]
 lines.append(f'| {title} | {a:,.0f} | {b:,.0f} | {b-a:+,.0f} |'if unit==1 else f'| {title} MiB | {a:,.2f} | {b:,.2f} | {b-a:+,.2f} |')
lines+=['','全装统计默认完整着装单次绘制，关闭骨骼、线框和碰撞代理。外观着色器、眼睛及面部贴图沿用原始资产。模型及纹理下载取展厅自身计数，不含页面代码。资源体积包含历史兼容参考、全部动作轨道，以及允许双击浏览的离线副本。当前站点加载动作时同步读取已有的 V46、V47 对照，首次切换成本高于只加载 V48。','',
 '## 功能回归','',
 '| 环境 | 展厅 | 伙伴 | 主动作 | 交叉 | 关节和留出 | 身体检查 | 合计 |','|---|---:|---:|---:|---:|---:|---:|---:|']
for key,group in ui.items():lines.append('| '+key+' | '+' | '.join(map(str,group.values()))+' | '+str(sum(group.values()))+' |')
lines+=['','断言包含追视、眨眼、表情、拖动、透明区域命中、动作中断、全装深度、骨骼索引、体表增量、三种图层、十二个书签、腕部试验切换及切换前后偏移清零。结构页至少对每条动作切换三种图层，体表热图不会写回骨骼。V44 的 701–1276 和 1301–1397 时间轴以独立循环覆盖 673 个合法标签，核查新身体索引和有限数值。','',
 '## 证据范围','',
 'performance.json 含每段动作结果。httpperf.json、httpliveperf.json 与 httplegacyperf.json 记录逐次采样及 GPU 查询。其余 http 与 file JSON 记录交互断言。脚本通过不能证明无可见穿插。几何相交和画面判断应单独核对。','',
 '旧动作 1174 与 1193 的实际材质对比见 Show/Previews。V47 基线验证另存 httpbodyBaseline47.json、httpindexBaseline47.json。Site 容量按复测时完整目录统计，不含独立压缩包。独立网页压缩包的字节数和 SHA-256 见 WebZip48.json。空目录解压后恢复 244 项，472 个文件哈希全部相同。解压副本通过双击结构页、双击展厅及 HTTP 结构页共 340 条断言。改名导入后退动作的五项内容与原轨道字节一致，另有 30 条页面断言，见 extra_result.json、httplabExtra.json。']
(p/'网页性能与交互复测.md').write_text('\n'.join(lines)+'\n','utf8')
for k in ('V48 自动 · 17 段','实时播放 · 17 段','V44 历史回归'):print(k,summary[k])

