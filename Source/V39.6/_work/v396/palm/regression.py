"""Summarise the frozen tests and second-stage rescue, without changing the original blind run."""
from pathlib import Path
import json,hashlib,numpy as np,sys
p=Path(__file__).resolve().parent;held=p.parent/'held'
def load(f):return json.loads(f.read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def cuts(d,key):return np.array([f['cuts'].get(key,0)for f in d['rows']])
def desc(y):return '%d / %s'%(int((y>0).sum()),f'{y.sum():,}')
lines=['# 复测后的通用防穿保护层','', '以下结果属于已查看首次留出结果后的回归，不能计作新的盲测。衣层和手部接近不能直接推断为承重。','','## 激活与未激活的动作','', '| 片段 | 逐帧检查 | 首轮手与腿/内层交线 | 复测后 | 校正腕峰值 mm |','|---|---:|---:|---:|---:|']
names={'sit32':'第二组坐下','rise32':'第二组起身','turnleft':'左转','wavefull':'完整挥手','speed396':'未调参步态'}
meta={'rescue_sha256':sha(p/'rescue.py'),'items':{}}
changed=[];pending=[]
for n,title in names.items():
 src=held/('E_'+n+'.json')
 if not src.exists():pending.append(n);continue
 e=load(src);assert list(range(e['first'],e['last']+1))==[row['frame']for row in e['rows']]
 assert len(e['rows'])==e['frames']
 old=cuts(e,'body');count=int(old.sum());j={'frames':e['frames'],'initial_sha256':sha(src),'initial_pairs':count,'source_hash':e['source_hash']}
 if count:
  filename=p/('followup_'+n+'.json')
  if not filename.exists():pending.append(n);continue
  data=load(filename);log=load(p/('follow_'+n+'.json'));assert e['source_hash']==data['source_hash']
  assert len(e['rows'])==len(data['rows'])
  assert sum(int(t)for a in log['before'].values()for b in a.values()for t in b.values())==count
  new=cuts(data,'body');delta=float(max(log['max_mm']))
  j.update(method='rerun',after_sha256=sha(filename),trigger_frames=[row['frame']for row in e['rows']if row['cuts'].get('body',0)],changed=log['changes'])
  changed.append((title,e,data,j,log))
 else:
  j['method']='identity_early_return';new=old;delta=0.
 j.update(after_pairs=int(new.sum()),peak_wrist_mm=delta);meta['items'][n]=j
 lines.append('| '+title+' | '+str(e['frames'])+' | '+desc(old)+' | '+desc(new)+' | %.2f |'%delta)
lines.extend(['','计数为命中帧数 / 手和前臂对大腿及安全内层的三角形交线对数。首次留出采用 held/measure.py 的变形后网格检测。对首次全帧零命中的动作，rescue.py 的激活条件与原始完整四对网格检查相同。首次扫描到一处交线之前没有任何动画写入，零交线输入直接原样返回，因此这些片段采用逻辑等价验证，没有伪称再次完整渲染。对实际有命中的片段，重新从原始留出工程生成第一层手臂动作，驱动二次保护，然后重新计算衣物缓存并独立执行完整网格检测。',''])
if pending:lines.append('待测动作 '+', '.join(pending)+'。')
for title,e,data,j,log in changed:
 a,b=min(int(k)for k in log['changes']),max(int(k)for k in log['changes'])
 lines.extend(['## '+title,'','原冻结测试的触发帧为 '+', '.join('F'+str(f) for f in j['trigger_frames'])+'。根据相交面片法线、腿部与接触区域相对方向，测试小量沿不同方向释放的可行性，对最短可行步长做二分细化并保留约 1.15 mm 余量。腕部用原有 IK 平移，邻域为 ±5 帧、核宽 1.45 帧。实际改动 F%d–%d，左右腕峰值 %.3f、%.3f mm。按重新求值的手部三角形复核。'%(a,b,*log['max_mm']),'','| 接触组 | 冻结首轮 | 统一保护后重算 |','|---|---:|---:|'])
 for key,lbl in [('body','手臂与腿和内层'),('hands','双手'),('sock','手臂与袜'),('hand_pan','手与裙襟'),('cuff_pan','阔袖与裙襟'),('sleeve_pan','长袖与裙襟'),('leg_pan','腿与裙襟'),('seat','坐垫'),('hair','发丝'),('scarf','领巾')]:
  lines.append('| '+lbl+' | '+desc(cuts(e,key))+' | '+desc(cuts(data,key))+' |')
 lines.extend(['','复算衣物使用最终版袖根与扣件参数，因此衣服统计的变化还含袖口版本效应。不能将所有差值归因于手腕控制。重新计算的动作仍有衣片交叠。',''])
lines.extend(['## 复现与适用范围','','在 Blender 后台禁用自动脚本，用 blind_follow.py 传入首次留出动作名，如 sit32。默认调用系统 Python，亦可设置 PALM_HOST_PYTHON 环境变量。需保留同级 held/measure.py 和 held/frozen396 文件夹、对应的留出源工程及加载依赖。最后用普通 Python 运行 regression.py 汇总。允许传入全部片段名称重新执行未触发保护的零改动比较。','', '二次保护不替代全身碰撞求解器。只处理手和前臂对腿与贴身内层的离散交线，无法排除帧间快速贯穿、完全包埋且没有三角形交线的情况。存在超出 27 mm 搜寻范围、牵涉衣片或其他身体部位时，需要单独检查。未附加风场。'])
(p/'AfterBlind.md').write_text('\n'.join(lines),'utf8')
(p/'after_blind.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
print('pending',pending)
for i in lines[:13]:print(i)
