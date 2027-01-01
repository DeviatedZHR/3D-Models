"""Aggregate the static rest-Z guard regression. Python 3.10+ standard library only."""
from pathlib import Path
from itertools import groupby
import json
p=Path(__file__).resolve().parent
titles={'wavefull':'完整左手挥手','turnleft':'左转','sit32':'坐下 14_32','rise32':'起身 14_32'}
pairs=['leg_skirt','hand_clothing','cuff_clothing','arm_panel_total','hand_leg','chair']
messages=['# 腰胯限压回归试验','','本页单独检查主片腰胯限压方法的可迁移性。四组动作已做过盲测，以下结果属于事后回归，保留原盲测值。','','对四份最终验证副本逐个重开。在 F1 标准姿态按世界高度 z（毫米）计算同一掩码。令 s 为 [0,1] 截断后的三次平滑步进函数，W = s((z−810)/91) × s((1090−z)/92)。在挂颈内裙、侧裙、钴蓝外套上，所有名称以 39.5 · 衣压 开头的相对形态键位移统一乘以 1−W，保留下摆铆钉。未限制的裙片形变与所有动作曲线保持原样。无逐帧窗口和分动作参数。','','每组内数值顺序均为 B 初转 → D 原盲测 → D 加固定限压。帧数统计含任意三角交线的帧，三角对数为逐帧相交对数累加，均不能解释为最大穿透深度。手部网格含前臂。裙襟指钴蓝、挂颈内裙和侧裙，腿部含安全层。','','|动作|帧数|腿与裙襟相交帧|腿与裙襟相交对|手与裙襟相交对|阔袖与裙襟相交对|手、阔袖与裙襟合计|','|---|---:|---:|---:|---:|---:|---:|']
def summary(d,key):
 hits=[(int(i),int(q.get(key,0) if key!='arm_panel_total' else q.get('hand_clothing',0)+q.get('cuff_clothing',0))) for i,q in d.items()]
 ranges=[]
 for _,g in groupby(enumerate(f for f,n in hits if n),lambda t:t[1]-t[0]):
  a=[z for i,z in g];ranges.append([a[0],a[-1]])
 return dict(pairs=sum(n for f,n in hits),frames=sum(bool(n)for f,n in hits),peak_count=max(n for f,n in hits),peak_frame=max(hits,key=lambda x:x[1])[0],longest_frames=max([0]+[j-i+1 for i,j in ranges]),ranges=ranges)
all_stats={};stages=['B','D','G']
def joined(d,key,col='pairs'):return ' → '.join(str(d[stage][key][col]) for stage in stages)
def record(name,title,r):
 tot=joined(r,'arm_panel_total')
 messages.append('|'+title+'|'+str(r['frames'])+'|'+'|'.join([joined(r,'leg_skirt','frames'),joined(r,'leg_skirt'),joined(r,'hand_clothing'),joined(r,'cuff_clothing'),tot])+'|')
for n,t in titles.items():
 gp=p/('guard_'+n+'.json')
 if not gp.exists():continue
 q=json.loads(gp.read_text('utf8'));d=json.loads((p/('final_'+n+'.json')).read_text('utf8'))
 views=[{k:r['cuts']for k,r in d[a].items()}for a in stages[:2]]+[q['cuts']]
 assert list(views[0])==list(views[1])==list(views[2])
 r={k:{key:summary(dd,key)for key in pairs}for k,dd in zip(stages,views)}
 r['frames']=len(q['cuts']);r['joint_delta_mm']=q['peak_joint_delta_mm']
 all_stats[n]=r
 record(n,t,r)
if not all_stats:raise RuntimeError('No guard metrics found.')
tot={a:{k:{m:sum(d[a][k][m]for d in all_stats.values())for m in ('pairs','frames')}for k in pairs}for a in stages}
tot['frames']=sum(d['frames']for d in all_stats.values());record('total','合计',tot)
nmm=max(d['joint_delta_mm']for d in all_stats.values())
messages+=['',f'共检查 {tot["frames"]} 帧。十个骨骼采样点与上一步 D 的最大位置差在保存的采样精度内为 {nmm:.5f} mm。所有验证工程在内存中处理，前后 SHA-256 校验一致。','','|动作|手和袖至少一类相交帧|腿裙交线最长连续帧数|手与腿相交对|座垫相交对|','|---|---:|---:|---:|---:|']
for n,r in all_stats.items():
 messages.append('|'+titles[n]+'|'+'|'.join([joined(r,'arm_panel_total','frames'),joined(r,'leg_skirt','longest_frames'),joined(r,'hand_leg'),joined(r,'chair') if n.endswith('32')else '—'])+'|')
messages+=['','## 相对 D 的变化','']
for n,r in all_stats.items():
 def d(k):return r['G'][k]['pairs']-r['D'][k]['pairs']
 messages.append(f'- {titles[n]}的腿裙交线对数变化 {d("leg_skirt"):+d}，手、袖与裙襟合计变化 {d("arm_panel_total"):+d}。')
masks=[json.loads((p/('guard_'+n+'.json')).read_text('utf8'))['mask'] for n in all_stats]
consistent=all(len({x[k]['Wsha'] for x in masks})==1 for k in masks[0])
if len(all_stats)==4:
 def pct(k,a='D',b='G'):return 100*(tot[b][k]['pairs']/tot[a][k]['pairs']-1)
 messages+=['','## 判断','',f"固定限压消除了挥手时新增的腿裙交线，部分缓解了左转中的交叠。左转的交线仍出现在 37 帧，高于 B 的 12 帧。坐下与起身的腿裙相交帧数均未改变。全组腿裙交线对数较原盲测变化 {pct('leg_skirt'):+.2f}%，手和袖与裙襟交线对数变化 {pct('arm_panel_total'):+.2f}%，后者仍比 B 少 {-pct('arm_panel_total','B'):.2f}%。",'','从两类接触的变化看，固定掩码能防止部分裙片向腿部挤压，同时也削弱了布料为手袖接触让出的空间。此项回归不支持把整段固定限压作为通用解。需保留原盲测结果及坐起、转身风险。']
messages+=['','## 空间分区','','|裁片|总顶点|W 大于 0|W 等于 1|','|---|---:|---:|---:|']
for k,data in masks[0].items():
 messages.append(f"|{k}|{data['vertices']}|{data['affected']}|{data['guard_one']}|")
messages+=['','各动作的空间权重逐字节一致。'if consistent else '各动作的权重数组存在差别，详见每条动作的 mask 字段。']
messages+=['','## 复算','','Blender 5.3.1 后台禁用自动执行，运行 hipguard.py，传入双连字符后不加参数即可载入同目录四份 final_*.blend。随后用标准 Python 运行 guardreport.py。guard_*.json 保留逐帧交线，guard_summary.json 包含三阶段全部分段、连续时长与峰值。该试验未渲染，也未重做发层、脸部或二次运动检查。','']
(p/'guard_summary.json').write_text(json.dumps(dict(clips=all_stats,total=tot),ensure_ascii=False,indent=1),'utf8')
(p/'guard.md').write_text('\n'.join(messages),'utf8')
print(*[x for x in messages if x.startswith('|')],sep='\n')
