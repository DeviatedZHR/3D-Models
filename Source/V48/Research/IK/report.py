"""Publish full, unfiltered comparisons only within the experiment folder."""
from pathlib import Path
import csv,numpy as np,json
from numpy.linalg import norm
P=Path(__file__).resolve().parent
d=np.load(P/'audit.npz')
g=d['values']; raw=d['raw'].astype(float);mod=d['mod'].astype(float)
a=raw[:,:,4:]*1000;b=mod[:,:,4:]*1000;delta=b-a;n=len(a)
assert n==125 and np.array_equal(raw[:,:37],mod[:,:37]) and np.array_equal(raw[:,90:],mod[:,90:])
names=['手与腿','手与安全裤','手与主衣','宽袖口与主衣','袖筒与主衣','身体与袖部']
lines=['# 末端接触 IK 隔离试验','',
'此项试验没有接入 V47 主线。125 帧全部保留，正式回放仍采用原始骨骼轨道。身体和安全裤用冻结后的 V47 权重、姿态求解器重算。外层服装重新蒙皮，但沿用原挂接姿态的衣料增量，尚未与手的目标位置联合求解。','',
'[腕部接触试验.html](腕部接触试验.html) 可同步查看原始与试验的 125 帧局部深度渲染。F117 右手的指尖轮廓得到改善，但试验中掌背仍有腿部表面穿出，穿着外套时也可见局部残留。此处以工程色标识不同部位，未模拟材质透明度。','',
'## 手腕轨迹','',
'| 侧别 | 峰值 mm | 均方根 mm | 帧间改变量峰值 mm | 肘部位移峰值 mm | 两段骨长差峰值 mm | 手指相对腕部偏差峰值 mm |',
'|---|---:|---:|---:|---:|---:|---:|']
out={};curves={}
def row(values):lines.append('| '+' | '.join(values)+' |')
def writer(path,data):
 with (P/path).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]))
  w.writeheader();w.writerows(data)
rows=[dict(frame=i+1,t_sec=round(i/24,6))for i in range(n)]
for k,side,caption in [(0,'L','左'),(27,'R','右')]:
 wrist=41+k;elbow=39+k
 j=np.array([37,39,41])+k
 lengths=lambda v:norm(np.diff(v[:,j],axis=1),axis=-1)
 arm=abs(lengths(a)-lengths(b)).max()
 relative=norm(delta[:,wrist+1:wrist+16]-delta[:,wrist:wrist+1],axis=-1).max()
 assert np.array_equal(raw[:,wrist:wrist+16,:4],mod[:,wrist:wrist+16,:4])
 u=delta[:,wrist];t=norm(u,axis=-1);curves[side]=t
 info=dict(peak_mm=t.max(),rms_mm=np.sqrt(np.mean(t*t)),peak_step_mm=norm(np.diff(u,axis=0),axis=-1).max(),peak_elbow_mm=norm(delta[:,elbow],axis=-1).max(),segment_error_mm=arm,relative_fingers_mm=relative)
 assert arm<.001 and relative<.001 and t.max()<24.001
 out[side]=info
 row([caption]+[f'{v:.3f}' if v>.001 else f'{v:.6f}' for v in info.values()])
 for i,r in enumerate(rows):
  for tag,block in [('before',a),('after',b),('delta',delta)]:
   for label,value in zip('xyz',block[i,wrist]):r[side+'_'+tag+'_'+label+'_mm']=round(value,6)
  r[side+'_norm_mm']=round(t[i],6)
writer('wrist.csv',rows)
lines+=['','wrist.csv 使用 Blender 世界坐标，X、Y、Z 单位为毫米。均方根取整条三维位移的平方均值开根号，包含未改动帧。骨长差按每帧原肩至肘、肘至腕的欧氏距离分别核对。手和各指骨保持原朝向和相对位置。','',
'## 同一套检测下的变化','',
'| 对象 | 几何交帧 | 相交三角对次 | 交线 ≥12 mm 帧 | 交线 ≥40 mm 帧 | 最长无遮挡交线 mm | 最大内陷 mm |',
'|---|---:|---:|---:|---:|---:|---:|']
fmt=lambda x:' → '.join(f'{v:.2f}'for v in x)
detailed=[]
for j,label in enumerate(names):
 st=[]
 for k,v in enumerate(g[:,:,j]):
  for i,w in enumerate(v):
   detailed.append(dict(pair=str(d['groups'][j]),mode=['original','ik'][k],frame=i+1,intersections=int(w[0]),line_mm=round(w[1],5),cross_scale_mm=round(w[2],5),inside_mm=round(w[3],5)if not j else '',unoccluded_peak_mm=round(w[4],5)))
  st.append(dict(cross_frames=int(np.sum(v[:,0]>0)),pairs=int(v[:,0].sum()),unoccluded_12=int(np.sum(v[:,4]>=12)),unoccluded_40=int(np.sum(v[:,4]>=40)),peak_mm=v[:,4].max(),depth_mm=v[:,3].max() if j==0 else None))
 row([label]+[fmt(pair) if isinstance(pair[0],float) else '—' if pair[0]is None else ' → '.join(map(str,pair))for pair in zip(*(q.values()for q in st))])
 out[str(d['groups'][j])]=st
writer('intersections.csv',detailed)
lines+=['','每列为主线 → 隔离试验。手按腕至中指方向超过 15 mm 的顶点划分，腿取绑定高度 466–946.03 mm 内的腰胯与腿部三角面。交线由八个固定世界方向做视线遮挡测试，每帧取单方向可见投影线长的最大值。该几何信号用于排查风险，不等同于肉眼可见问题数。主衣含 0940、0944 和 0946。只有手腿一组用六向射线至少四票判内并测到最近三角形的距离，故其他行留空。腿部截面有开口，深度是估计值。','',
'## 关键帧','',
'| 帧 | 左腕偏移 mm | 右腕偏移 mm | 手腿内陷 mm | 手腿无遮挡交线 mm | 手与主衣无遮挡交线 mm |',
'|---|---:|---:|---:|---:|---:|']
for f in [5,16,64,87,106,107,117,125]:
 i=f-1;row([f'F{f:03d}']+[f'{v[i]:.2f}'for v in curves.values()]+[fmt(g[:,i,j,k])for j,k in [(0,3),(0,4),(2,4)]])
lines+=['','## 方法与判断','',
'1. 以 V47 当帧蒙皮与姿态增量后的 5,056 个腿部三角形建树，两手各按索引每四个点采一个，分别取 965 与 963 处接触样本。有限差分估计向外的方向。深层重叠时加入腕至中指轴上的掌心相对大腿轴的径向分量。统计表使用全部三角面和手部顶点，不做该抽样。',
'2. 目标总长限 24 mm。在脊柱局部用 σ 为 1.45 帧的双向高斯平滑。将肘部弯曲平面随整臂最短旋转搬运，两段骨长和余弦定理解出肘腕位置，保持肩根固定。限制肘部移动 26 mm、单段旋转 0.14 弧度，超出时逐级回退。此平滑需要未来样本，仅供离线测试。',
'3. 手与腿的几何交帧及无遮挡交线都有改善，F117 仍残留约 14 mm 内陷。右腕在多数时段接近限幅，手与主衣的较长交线和交对总数反而增长。单独移动双腕不足以解决衣物及深层人体接触，暂不建议替换原始动捕。下一步应将衣物和手部目标联合求解，并加入手势偏离代价。','',
'复算时先执行 solve.py 再执行 report.py，均从脚本目录推定工程根。source.json 记录输入和试验文件校验值。seat-ik-test.bin 为 156 骨每帧 XYZW 四元数及米制 XYZ 世界位置，seat-ik-body.npz 为与其配套的身体和安全裤增量。请勿把主线身体缓存叠加到试验动画上。']
(P/'试验记录.md').write_text('\n'.join(lines)+'\n','utf8')
(P/'summary.json').write_text(json.dumps(out,indent=2),'utf8')

