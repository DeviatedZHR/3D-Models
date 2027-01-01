"""Summarize supplementary body support measurements and sleeve predictions, separate from full evaluated-mesh audits."""
from pathlib import Path
import json,numpy as np
from report import labels,load
p=Path(__file__).resolve().parent
summary=load('summary')
def two(vals,fmt=','):return ' → '.join(format(x,fmt)for x in vals)
out=['# 独立测试的附加观察','','## 内袖压力预估','','取 E′ 的姿态、缓存和骨骼变换。重建每帧长袖与白内袖位置，按同侧交线触发内圈压力约束，之后进行时间平滑。计数单位为相交三角对及至少一侧有交线的帧数。右两列是代理几何预测，未把预测烘焙到角色上。预测不计末端形态键压缩，可能与实际求值网格存在小差异。','', '|动作|总帧|D 实测交线帧|E 实测交线帧|预测交线帧 约束前 → 后|预测三角对 约束前 → 后|','|---|---:|---:|---:|---:|---:|']
tot=np.zeros(7,'i');result={}
for k,name in labels.items():
 pred=load('predict_'+k);r=load('retest_'+k)
 assert pred['sample_cache']==r['same_cache_sha'] and pred['source_cache']==r['final_sha']
 d,e=[summary[k][i]['cuts']['liner']['frames']for i in 'DE'];n=r['frames']
 out.append(f"|{name}|{n}|{d}|{e}|{two(pred['frames'])}|{two(pred['pairs'])}|")
 tot+=[n,d,e,*pred['frames'],*pred['pairs']]
out.append(f'|合计|{tot[0]}|{tot[1]}|{tot[2]}|{two(tot[3:5])}|{two(tot[5:7])}|')
out+=['','## 手与衣物距离','','保持相同姿态时间点，沿用主片冻结分区，CMU 14_32 坐下及起身从各自第一帧起每隔三帧采样并包含末帧。比较 D 与 E′，两组均未附加主片的坐稳支撑层、后续手腿纠偏和裙面回落。','','每个姿态将掌根、掌心、五指指腹单独投至蓝外衣、白裙及拼接侧裙的最近表面。表格给出每个区域最近 10% 分位距离的跨帧中位数，指腹列每帧取五指中最贴近一指。阈值列为掌心至少约一成区域落在 5 mm 内的样本数。无符号距离小可能伴随穿插，必须结合交线和画面判读。','', '|动作|侧别|样本数|掌根 mm|掌心 mm|最贴近的指腹 mm|掌心近衣样本|','|---|---|---:|---:|---:|---:|']
for k in ['sit32','rise32']:
 x,y=[load('support_'+t+'_'+k)for t in ('D','R')]
 assert x['mask_sha']==y['mask_sha'] and list(x['sampled'])==list(y['sampled'])
 result[k]={}
 for h,side in zip('LR',['左','右']):
  buf=[np.array([part[h]for part in z['sampled'].values()])[:,:,1]for z in [x,y]]
  slim=np.array([np.column_stack((a[:,0],a[:,1],np.min(a[:,2:],axis=1)))for a in buf])
  med=np.median(slim,axis=1);ct=np.sum(slim[:,:,1]<5,axis=1)
  out.append('|'+'|'.join([labels[k],side,str(slim.shape[1])]+[two(val,'.1f')for val in med.T]+[two(ct)])+'|')
  result[k][h]=dict(labels=['D','E′'],regions=['heel','center','closest_digit'],median_mm=med.round(4).tolist(),sample_count=slim.shape[1],sample_under5_center=ct.tolist())
out+=['','## 第二组坐下尾段','','尾段两时刻分别取实渲 F957 最近的采样点和落座动作最后一帧。距离仍用上表同一口径。','', '|本地帧|左掌心 mm，D → E′|右掌心 mm，D → E′|','|---|---:|---:|']
for f in ('956','964'):
 d,r=[load('support_'+t+'_sit32')['sampled'][f]for t in ('D','R')]
 out.append('|'+'|'.join([f]+[two([d[h][1][1],r[h][1][1]],'.1f')for h in 'LR'])+'|')
out+=['','实际斜侧观察中，第二组坐下的本地 F957 双手仍有前抬，位置尚未形成稳定的全掌承托。起身 F951 指尖从裙面释放得更清楚。这两帧是初测 E 和 D 的对照，保留原始实渲图供复看。']
(p/'补充观察.md').write_text('\n'.join(out)+'\n','utf8')
(p/'supplement.json').write_text(json.dumps(dict(palm=result,lining=dict(total=int(tot[0]),actual_frames=tot[1:3].tolist(),predicted_frames=tot[3:5].tolist(),predicted_pairs=tot[5:7].tolist())),indent=1,ensure_ascii=False),'utf8')
print('\n'.join(v for v in out if v.startswith('|')))
