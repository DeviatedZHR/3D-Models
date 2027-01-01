"""Screen-space skin visibility audit. Report complete view data separately from the geometric tests."""
from pathlib import Path
from collections import defaultdict
from itertools import groupby
import json,csv,math
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_bytes())
def ranges(ids):
 return [(v[0],v[-1])for _,group in groupby(enumerate(ids),lambda x:x[1]-x[0])for v in [[i for _,i in group]]]
def label(n):
 return '显著'if n>=40 else '中'if n>=12 else '小'if n>=4 else '微量'if n else '未检出'
def percentile(v,q):
 x=sorted(v);a=(len(x)-1)*q;f=a-int(a)
 return x[int(a)]*(1-f)+x[math.ceil(a)]*f
names=['自由袖段','近肩至肘部','袜筒内小腿']
angles=[0,90,-90,-140]
pitch=[0,0,0,-12]
data={}
for ver,captures in [(47,['Reference47','History47']),(48,['Audit48','Legacy48'])]:
 rows=defaultdict(dict)
 for cap in captures:
  source=load(cap)
  assert source['angles']==angles
  for row in source['frames']:
   i=row['id'];t=row['frame']
   assert t not in rows[i]and len(row['views'])==4
   rows[i][t]=row['views']
 data[ver]=rows
assert sum(map(len,data[47].values()))==2372
assert sum(map(len,data[48].values()))==2611
assert all(list(v)==list(data[48][key])for key,v in data[47].items())
def flatten(v):return list(v)+['']*(5-len(v))
def peak(v,part):return max((view[part][0],a)for a,view in enumerate(v))
def txt(l):return '、'.join(str(a)if a==b else str(a)+'–'+str(b)for a,b in l)or '无'
def write(name,head,items):
 with (p/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  t=csv.writer(f);t.writerow(head);t.writerows(items)
write('显色逐帧',['版本','轨道','帧','水平角','俯仰角']+[n+k for n in names for k in ['像素','x0','y0','x1','y1']],
 ([v,id,t,angles[a],pitch[a]]+sum((flatten(u)for u in frame),[])for v,clips in data.items()for id,clip in clips.items()for t,views in clip.items()for a,frame in enumerate(views)))
spans=[]
for v,clips in data.items():
 for id,clip in clips.items():
  for j in range(3):
   for a in range(4):
    values={t:views[a][j][0]for t,views in clip.items()}
    for lo,hi in ranges([t for t,n in values.items()if n>=4]):
     worst=max(range(lo,hi+1),key=values.get)
     spans.append([v,id,names[j],angles[a],pitch[a],lo,hi,hi-lo+1,(hi-lo+1)/24,worst,values[worst],label(values[worst])])
write('显色区间',['版本','轨道','分区','水平角','俯仰','首帧','末帧','帧数','秒','峰值帧','像素峰值','面积分级'],spans)
lines=['# V48 全装实材质逐帧检查','','## 方法与判读边界','',
 '使用本机 Edge、WebGL 2 与原始 Three.js 着色器。V47 与 V48 各帧均绘制正面、左右侧、后斜四个完整着装视图。每个视图 372 × 870 像素，水平角依次为 0°、90°、−90°、−140°，最后一个视图俯仰 −12°，其余为 0°。相机跟随根节点，纵向跨度 2.37 米。宽动作可能超出竖幅边缘。以角度和取景相同的画面复测，不能替代八向投影。','',
 '第一次绘制保留实际材质，送入回放视频。第二次只在独立检测画布的身体着色器中标记三个分区，其他网格、衣料、深度缓冲规则和透明度保持不变。读取两次像素，主色分量 >180、次色 <75，且主色增量 ≥20 或任一分量变化 ≥90，计一次该分区显色。区域按静置骨架肩到腕投影分段，肩轴 45–250 mm、250–340 mm，以及小腿静置高度 140–420 mm。肩头和袖口开口设计可能带来正常可见，窄缝和半透明遮挡可能漏检。衣料与衣料之间的穿插无法从此表判定。','',
 '以单帧四个角度的最大像素数计，1–3 为微量、4–11 为小、12–39 为中、40 以上为显著。分级只表示投影面积，不代表穿深或审美严重性。下表呈现达到 4 像素的帧数与峰值。原始数据见 [显色逐帧](显色逐帧.csv)，连续时间和机位见 [显色区间](显色区间.csv)。逐帧表保留全部零命中和微量值，坐标原点在各镜头左上角。','',
 '## 同源对照','', '| 区域 | 总帧 | V47 ≥4 px | V48 ≥4 px | V47 ≥40 px | V48 ≥40 px | V47 总像素 | V48 总像素 |','|---|---:|---:|---:|---:|---:|---:|---:|']
for j in range(3):
 val={v:[peak(views,j)[0]for id in data[47]for views in data[v][id].values()]for v in data}
 ns=[sum(k>=q for k in val[v])for q in [4,40]for v in val]+[sum(a)for a in val.values()]
 lines.append('| '+names[j]+' | 2372 | '+' | '.join(map(str,ns))+' |')
print(*lines[-3:],sep='\n')
lines+=['','总像素为各帧四向最大值之和，便于查看少数大面积显露。', '', '## 每段峰值与连续时间','', '| 轨道 | 范围 | 分区 | V47 ≥4 | V48 ≥4 | P95 px | 峰值 px | 机位 | 峰值帧 | 最长段 | 秒 |','|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|']
for id,views in data[48].items():
 for j in range(3):
  v={t:peak(x,j)for t,x in views.items()};t=max(v,key=v.get);n,a=v[t]
  r=ranges([k for k,(m,b)in v.items()if m>=4])
  l=max(r,key=lambda u:u[1]-u[0])if r else None
  old=sum(peak(x,j)[0]>=4 for x in data[47][id].values())if id in data[47]else '—'
  lines.append(f'| {id} | {min(v)}–{max(v)} | {names[j]} | {old} | {sum(b-a+1 for a,b in r)} | {percentile([q[0]for q in v.values()],.95):.1f} | {n} | {str(angles[a])+"°"if n else "—"} | {t if n else "—"} | {txt([l])if l else "—"} | {(l[1]-l[0]+1)/24 if l else 0:.3f} |')
lines+=['','## 真实浏览器常速与半速回放','',
 '将所有源帧按原顺序编码为每秒 24 帧的 AVC，在独立 Edge 解码器中同步播放常速与半速。视频仅加同帧标签、基底和镜头说明。按 requestVideoFrameCallback 核对呈现时间戳，另存浏览器自行报告的丢帧数。首末帧或回调合并均可能造成未收到报告。回调统计是自动检测，不代表逐帧人工确认。未逐帧人工检查部分仍需抽审。','',
 '| 回放 | 倍速 | 总帧 | 解码 | 浏览器丢帧 | 回调未报告 | 实耗 s |','|---|---:|---:|---:|---:|---:|---:|']
missing=[]
for tag in ['Audit48','Legacy48']:
 for r in load('Play'+tag):
  lines.append(f"| {tag} | {r['rate']} | {load(tag)['count']} | {r['decoded']} | {r['dropped']} | {len(r['missing'])} | {r['elapsed']:.2f} |")
  for i,g in groupby(r['missing'],key=lambda t:t[0]):missing.append(f"- {tag} {r['rate']}×，{i} 的 {txt(ranges([x[1]for x in g]))}。")
lines+=['','未收到对应时间戳的帧如下。','']+(missing or ['两个速度均收到全部源帧的时间戳。'])
if (p/'Repeated48.json').exists():
 repeats=load('Repeated48');checks=[r for a in repeats.values()for r in a]
 n=sum(len(r['missing']) for r in checks);m=sum(len(r['unreported'])for r in checks)
 lines+=['','## 缺失回调区间单独复播','',f'保留上述首测。同时以每段原测试速度重新定位并单独回放缺失区间。{n} 个缺失时间戳中，复测收到 {n-m} 个，仍未收到 {m} 个。见 [Repeated48.json](Repeated48.json)。这不改变首遍的丢帧结果。']
lines+=['','衣饰实渲的单帧目视结论和未查范围见 [实渲抽查](实渲抽查.md)。显色测试不能反映完整的可见穿模率。']
(p/'画面逐帧复测.md').write_text('\n'.join(lines)+'\n','utf8')

