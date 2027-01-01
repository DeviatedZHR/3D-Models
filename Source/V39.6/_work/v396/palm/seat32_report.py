from pathlib import Path
import json,numpy as np
p=Path(__file__).resolve().parent
r=json.loads((p/'seat32.json').read_text('utf8'))
a,b=r['span']; ts=np.arange(a,b+1)
q=np.array(r['delta']); g=np.array(r['gate'])
def out(m):
 return ', '.join(map(str,ts[m])) or '无'
txt=['# 第二组坐下 · 锁定贴掌参数的单独复测','',
'取 CMU 14_32 第二组坐下的 54 帧。前后均已完成肩、腕、指控制及二次防穿，并使用同一压力代理衣料缓存。只给后组加主片原样的 seat.solve 及 seat_soft.conservative。未改主片、门槛、系数或骨架，未手调动作。这里的“前”不代表 D 原版。','',
f'在复测前，每隔 13 个顶点核对手部和衣料输入缓存，最大差 {r["warmstart_max_mm"]} mm。','']
for i,l in enumerate('左右'):
 txt.append(f'- {l}手门控峰值 {g[:,i].max():.3f}，最大腕部平移 {np.linalg.norm(q[:,i,:3],axis=1).max():.3f} mm、转角 {np.degrees(np.linalg.norm(q[:,i,3:6],axis=1)).max():.3f}°，变化帧为 {out(np.max(abs(q[:,i]),axis=1)>1e-7)}。')
txt+=['','## 裙面距离（mm）','','取掌区评估顶点至挂颈内裙、侧裙和钴蓝外层三角面的最近距离，各栏为逐帧最小值的时间中位数。指腹为食指至小指，不计拇指。点接近计数要求同手掌根或掌心和至少一非拇指指腹各有一个顶点距衣料 <5 mm。仅说明邻近，不代表面积、承重或无穿插。末十帧是统一观察窗。','',
'|区段|手|掌根|掌心|拇指|食指|中指|无名指|小指|最近指腹|掌指皆近帧|','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
def pair(x,y):return f'{x:.2f}→{y:.2f}'
for x,y in [(a,b),(b-9,b),(944,944),(957,957),(964,964)]:
 for key,l in zip('LR','左右'):
  vals=[]
  for tag in ['before','after']:
   v=np.array([d[key]['gap'] for d in r[tag] if x<=d['frame']<=y])[:,:,0]
   pad=v[:,3:].min(1)
   vals.append([*np.median(v,axis=0),np.median(pad),int(((v[:,:2].min(1)<5)&(pad<5)).sum())])
  txt.append('|'+f'{x}–{y}|{l}|'+'|'.join(pair(u,v)for u,v in list(zip(*vals))[:-1])+f'|{vals[0][-1]}→{vals[1][-1]}|')
txt+=['','## 手及前臂交线（命中帧数 / 三角对）','','基于 Blender 同帧评估网格逐三角检测，含掌部、手指、腕及前臂。三角对数量不等于深度、穿透体积或可见像素。未重算贴掌后的双向衣料压力。','',
'|侧别|双腿|安全层|内裙|侧裙|钴蓝外层|','|---|---:|---:|---:|---:|---:|']
def count(v):return f'{np.count_nonzero(v)}/{sum(v)}'
for key,l in zip('LR','左右'):
 vals=[np.array([d[key]['hits']for d in r[tag]])for tag in ['before','after']]
 txt.append('|'+l+'|'+'|'.join(count(u)+'→'+count(v)for u,v in zip(*[ar.T for ar in vals]))+'|')
txt+=['','左右手与前臂互碰 '+'→'.join(count([d['mutual']for d in r[tag]])for tag in ['before','after'])+'。','',
'复现需原有 held/frozen396、held/measure.py、final_sit32.blend、palm 目录的控制源码、zone_ref.npy，以及 blind_follow.py 的 sit32 复测生成的 follow_sit32.json、sit32_newx.npz 和 sit32_newy.npz。用 Blender 后台执行 seat32.py，再运行 seat32_report.py。逐帧记录和源文件指纹见 seat32.json。']
s='\n'.join(txt)
(p/'Seat32.md').write_text(s+'\n',encoding='utf8')
print(s)
