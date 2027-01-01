"""Aggregate all frames and compare against each original, without choosing successful poses."""
import json,sys,math
from pathlib import Path
from itertools import groupby
import numpy as np
p=Path(__file__).resolve().parent
def load(n):return json.loads((p/(n+'.json')).read_text('utf8'))
def nearest(q):return round(float(q),4)
def norm(v):return np.linalg.norm(v,axis=-1)
def col(rows,k):return np.array([r['cuts'].get(k,0)for r in rows])
def cuts(rows,k):
 a=col(rows,k)
 return dict(frames=int(np.count_nonzero(a)),pairs=int(a.sum()),max_run=max([sum(1 for _ in group)for status,group in groupby(a>0)if status]+[0]),peak_pairs=int(a.max()),peak_frame=rows[int(a.argmax())]['frame']if a.max()else None)
def stats(q):
 rows=q['rows'];j=np.array([r['joints']for r in rows]);out={}
 assert [r['frame'] for r in rows]==list(range(q['first'],q['last']+1))
 H=j[:,11]-j[:,10]
 out['trunk_deg']=nearest(np.degrees(np.arctan2(norm(H[:,:2]),H[:,2])).max())
 out['wrist_top_L_mm']=nearest(j[:,0,2].max());out['height_L_mm']=nearest((j[:,0,2]-j[:,2,2]).max());out['shoulder_up_L_mm']=nearest((j[:,2,2]-j[:,11,2]).max())
 out['foot_min_mm']=[nearest(min(r['feet'][i][0] for r in rows))for i in range(2)]
 out['flat_slip_mm']=[]
 for i in range(2):
  x=[r['feet'][i][1]for r in rows if r['feet'][i][1]is not None]
  out['flat_slip_mm'].append([len(x),nearest(np.mean(x)),nearest(max(x))] if x else [0,None,None])
 out['reach_mm']=[nearest(norm(np.diff(j[:,i,:],axis=0)).sum())for i in range(2)]
 out['cuts']={k:cuts(rows,k)for k in 'body body_L body_R leg under digit_leg digit_under palm_leg palm_under arm_leg arm_under hands hand_pan cuff_pan sleeve_pan leg_pan scarf fitting wrist_hardware liner sock seat face hair hair_collar'.split()}
 out['body_frames']=[r['frame']for r in rows if r['cuts'].get('body',0)]
 return out,j
def summary(alias):
 q=load('D_'+alias);old,v=stats(q);z={'first':q['first'],'last':q['last'],'frames':len(v),'D':old}
 if alias!='speed396':
  prev=load('../../v395/arm/hold/final_'+alias)
  h=prev['D'];z['V395_check']={}
  for a,b in [('hand_leg','body'),('hand_clothing','hand_pan'),('cuff_clothing','cuff_pan'),('leg_skirt','leg_pan')]:
   z['V395_check'][b]=sum(r['cuts'].get(a,0)for r in h.values())-old['cuts'][b]['pairs']
 if (p/('E_'+alias+'.json')).is_file():
  e=load('E_'+alias);new,w=stats(e);assert e['joints']==q['joints']and e['source_hash']==q['source_hash']
  z['E']=new;z['delta_mm']={}
  for i,k in enumerate(q['joints']):
   d=norm(w[:,i]-v[:,i])
   z['delta_mm'][k]=dict(mean=nearest(d.mean()),p95=nearest(np.percentile(d,95)),peak=nearest(d.max()),at=int(d.argmax())+q['first'],dz_min=nearest((w[:,i,2]-v[:,i,2]).min()),dz_max=nearest((w[:,i,2]-v[:,i,2]).max()),diff_peak=nearest(norm(np.diff(w[:,i]-v[:,i],axis=0)).max()))
 return z
labels={'wavefull':'完整左手挥手','turnleft':'左转','sit32':'CMU 14_32 坐下','rise32':'CMU 14_32 起身','speed396':'独立变速行走'}
if __name__=='__main__':
 result={n:summary(n)for n in labels if (p/('D_'+n+'.json')).is_file()}
 print('name','frames','body','digits leg','digits inner','hand panels','cuffs','long sleeves','leg panels','hair','differences')
 for n,v in result.items():
  print(n,v['frames'],' '.join(str([v[q]['cuts'][k]['frames']for q in 'DE' if q in v]) for k in ['body','digit_leg','digit_under','hand_pan','cuff_pan','sleeve_pan','leg_pan','hair']),v.get('V395_check',{}))
 if len(result)!=5 or not all('E'in y for y in result.values()):sys.exit(0)
 print('all code matching?',len({json.dumps(load('method_'+n)['code'],sort_keys=True)for n in result})==1)
 (p/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
 table=['# V39.6 · 接触回归与独立样本检查','','使用旧验证副本直接作为 D，对每个动作应用同一组 V39.6 初测函数得到 E。阔袖内圈采用改动前的固定方式。终版袖口及金属件的数据单独列在《终版袖口复核》。五条轨迹共 418 帧，按 24 fps 逐帧检查。前四条是回归，只有最后一条是本次新留出。独立片段与原动作库的变速行走来自同一条长录制，时间段完全分离。没有用接触指标回改各片段的动画。','','## 手部与腿及贴身层','','数字为 D → E。每格为发生三角交线的帧数。区域间可能重合。','', '|动作|总帧|手臂和手对腿或贴身层|指与腿|指与贴身层|掌与腿|掌与贴身层|手臂左右互交|','|---|---:|---:|---:|---:|---:|---:|---:|']
 def table_rows(keys,metric):
  for n,v in result.items():
   pad=[labels[n],str(v['frames'])]
   for key in keys:pad.append(' → '.join(f"{v[t]['cuts'][key][metric]:,}"for t in 'DE'))
   table.append('|'+'|'.join(pad)+'|')
 table_rows(['body','digit_leg','digit_under','palm_leg','palm_under','hands'],'frames')
 table+=['','## 服装夹层与硬件','','三角交线对数依赖网格密度，不能理解为可见破面数或穿透深度。此表仅做同动作同拓扑对照。','', '|动作|总帧|手与裙襟|阔袖与裙襟|长袖与裙襟|腿和内层与裙襟|手袖与领巾蓝缎|袖扣与裙襟|','|---|---:|---:|---:|---:|---:|---:|---:|']
 table_rows(['hand_pan','cuff_pan','sleeve_pan','leg_pan','scarf','wrist_hardware'],'pairs')
 table+=['','## 其他交线','','下表单位为命中帧。座垫只检测第二组坐起，其他片段没有座椅接触任务。头发取主发网格，另测翻领。快速响应、透过表面及完全包含的几何，单靠逐帧交线不能排除风险。','', '|动作|总帧|主发与手袖|主发与翻领|面部与手袖及翻领|手袖与腰扣胸饰|内外袖|椅与腿裙|','|---|---:|---:|---:|---:|---:|---:|---:|']
 table_rows(['hair','hair_collar','face','fitting','liner','seat'],'frames')
 table+=['','## 动作变化','','关节差值为 E 相对于 D 的帧间同一骨点位移上限，单位 mm。躯干角取 Spine 到 Neck 连线对竖直的最大夹角。','', '|动作|腕最大差 左/右|肩端最大差 左/右|肘最大差 左/右|左手腕顶点高度|躯干倾角 °|最低鞋底 Z|','|---|---:|---:|---:|---:|---:|---:|']
 for n,v in result.items():
  a=[labels[n]]
  for k in ['Wrist','UpperArm','Forearm']:a.append(' / '.join("%.2f"%v['delta_mm'][k+'.'+h]['peak']for h in 'LR'))
  for k in ['wrist_top_L_mm','trunk_deg','foot_min_mm']:a.append(' → '.join('%.2f'%(min(v[t][k])if k=='foot_min_mm'else v[t][k])for t in 'DE'))
  table.append('|'+'|'.join(a)+'|')
 table+=['','## 复算口径','','手部区域由细分后网格上 DEF 手指、腕部和前臂顶点权重之和的最大值决定。身体接触总计包含手及前臂两侧，腿为双腿本体，安全层为贴身内层。裙襟只计入蓝外衣、白内裙、拼接侧裙，沿用 V39.5 外推测试的对象集合，与主片更扩展的组合分开。逐帧 JSON 保存关节、足部、命中和来源哈希。summary.json 另含连续命中时长、峰值帧和分侧腕轨迹。','','验证角色使用原有独立测试姿态，未叠加主片专用的时间域缓存和风力。原 V39.5 测试的发束未叠加主片发链缓存，不能用本表判断新动作下的发丝惯性。']
 (p/'结果.md').write_text('\n'.join(table)+'\n','utf8')


