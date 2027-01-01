"""Compare source, first frozen pass and final wrist-anchored solver on the identical motion set."""
from pathlib import Path
import json
from report import load,labels
p=Path(__file__).resolve().parent
S=load('summary')
R={k:load('retest_'+k)for k in labels}
assert len({r['code']for r in R.values()})==1
assert len({json.dumps(load('method_'+n)['code'],sort_keys=True)for n in labels})==1
assert sum(r['frames']for r in R.values())==418
columns=('D','E','E′')
comparisons={'cuff':('cuff_pan','cuff_panel'),'hardware':('wrist_hardware','hardware_panel')}
def comparison(k,kind,what):
 orig,trial=comparisons[kind]
 return [S[k][a]['cuts'][orig][what]for a in 'DE']+[R[k]['retest'][trial][what]]
def triple(nums):
 return ' → '.join(f'{a:,}' for a in nums)
def record(k):
 q=S[k];r=R[k]
 assert q['frames']==r['frames']
 assert r['source']==load('method_'+k)['source']
 assert [t['frame']for t in r['rows']]==list(range(q['first'],q['last']+1))
 for cn,report in r['retest'].items():
  ct=[x['pairs'][cn]for x in r['rows']]
  assert [report['frames'],report['pairs'],report['peak']]==[sum(1 for v in ct if v>0),sum(ct),max(ct)]
 assert [a['frame']for a in r['body_residual_recheck']]==sorted(a['frame']for a in r['body_residual_recheck'])
 assert q['E']['body_frames']==sorted(set(a['frame']for a in r['body_residual_recheck']))
 def fixed(k):
  return not any(sub in k for sub in ('阔口袖筒','袖箍与星扣'))
 return dict(source=r['source'],first=q['first'],last=q['last'],n=q['frames'],joint_mm=r['peak_joint_error_mm'],other_dress_delta_mm=max([float(v)for k,v in r['material_delta_mm'].items() if fixed(k)]),
  comparing={kind:{what:comparison(k,kind,what)for what in ('frames','pairs')}for kind in comparisons},
  residual=r['body_residual_recheck'],checks=r['retest'])
items={k:record(k)for k in labels}
total={kind:{what:[sum(t)for t in zip(*(i['comparing'][kind][what]for i in items.values()))] for what in ('frames','pairs')}for kind in comparisons}
brief=dict(order=columns,clips=items,overall=total,
 angles_changed=False,first_solver=load('method_turnleft')['code']['cloth.py'],final_solver=R['turnleft']['code'],
 joint_max_mm=max(q['joint_mm']for q in items.values()),other_max_mm=max(q['other_dress_delta_mm']for q in items.values()))
brief.pop('angles_changed')
p.joinpath('retest_summary.json').write_text(json.dumps(brief,indent=1,ensure_ascii=False),'utf8')
out=['# V39.6 终版袖口复核','','五个片段共 418 帧。先保存 V39.5 的参考状态 D 和初测 E，随后复用输入，改为终版阔袖固定设置 E′。E′ 的自由度从前臂轴外 45 mm 开始渐变，至 63 mm 释放，固定代理上自由度小于 0.22 的点。肩部和手部算法保持不变。两轮均未套用主片裙面压力限制，也未对片段或个别帧重设动作。','','D → E → E′ 为同一时间轴的三次结果。仅初测时的变速行走属于新留出，E′ 对同一段做回归。帧号沿用独立测试工程。同一帧多对交线只算一次命中帧，单独保留交线的三角对数。','', '![五个片段的阔袖与裙襟交线](retest.svg)','','|动作|帧数|阔袖与裙襟命中帧|阔袖与裙襟三角对|袖箍与裙襟命中帧|袖箍与裙襟三角对|','|---|---:|---:|---:|---:|---:|']
for k,q in list(items.items())+[('',{'n':418,'comparing':total})]:
 out.append('|'+'|'.join([labels.get(k,'合计'),str(q['n'])]+[triple(q['comparing'][piece][what])for piece in comparisons for what in ('frames','pairs')])+'|')
out+=['','## 复核边界','','下表仅统计终版阔袖和袖扣，其它部位的全量交线见首轮《结果》。手与腿、贴身内层的残留另行复验。','', '|动作|阔袖与双腿、贴身层或袜子|阔袖与主发|阔袖与翻领|阔袖与领巾蓝缎|两阔袖互交|袖扣与双腿、贴身层或袜子|袖扣与主发|','|---|---:|---:|---:|---:|---:|---:|---:|']
for k,q in items.items():
 out.append('|'+'|'.join([labels[k]]+[str(q['checks'][key]['frames'])for key in ('cuff_body','cuff_hair','cuff_collar','cuff_silk','left_right_cuffs','hardware_body','hardware_hair')])+'|')
out+=['','## 轨迹与残留','','E 和 E′ 在每帧比较 13 个骨点。所有样本中位置差最大 %.6f mm。除了阔袖与附属袖箍，其他 11 件衣料与装饰的局部形变差最大 %.6f mm。'%(brief['joint_max_mm'],brief['other_max_mm']),'']
for k,q in items.items():
 for h in q['residual']:
  out+=[f"- {labels[k]}，局部 F{h['frame']}，{'左'if h['hand']=='L'else'右'}手与{'腿部'if h['target']=='legs'else'贴身层'}仍有 {h['hits']} 对三角交线。交线周围五环内，手部顶点沿目标最近三角面法线的最大内向分量约 {h['local_normal_peak_mm']:.2f} mm。"]
out+=['','局部法线估值受开放边界、法线方向及曲面形状影响，只用于定位接触程度。交线覆盖或减少不直接等于画面可见穿透的程度。逐帧接触、关节误差和输入摘要保存在 retest_动作名.json 中。']
p.joinpath('终版袖口复核.md').write_text('\n'.join(out)+'\n','utf8')
# Direct vector plot of a quantitative measurement, without raster editing.
T=['<svg xmlns="http://www.w3.org/2000/svg" width="1090" height="605" viewBox="0 0 1090 605" role="img" aria-label="五个片段中阔袖与裙襟的交线帧数和三角对数"><rect width="1090" height="605" fill="#f9fafc"/><g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#213150">']
def caption(x,y,text,sz=16,wt=400,fill='#213150',anchor='start'):
 T.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{wt}" fill="{fill}" text-anchor="{anchor}">{text}</text>')
def bar(x,y,w,h,fill):
 T.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="2" fill="{fill}"/>')
caption(28,40,'阔袖与裙襟的交线',26,700)
pal=['#596f91','#b17b2c','#147e79']
for j,t in enumerate(('D 原版','E 初测','E′ 终版袖口')):
 bar(630+j*136,26,22,13,pal[j])
 caption(660+j*136,39,t)
caption(28,80,'片段 / 总帧数',16,600)
caption(248,80,'命中帧数   ·   条长按各自动作时长归一',15,600)
caption(661,80,'三角对数   ·   条长按各组三版峰值归一',15,600)
for i,(k,q)in enumerate(items.items()):
 y=111+i*91
 bar(28,y-14,1028,1,'#dbe2ec')
 caption(28,y+21,labels[k],17,700)
 caption(28,y+49,f"{q['n']} 帧",16,400,'#586783')
 for x,what in ((248,'frames'),(661,'pairs')):
  trip=q['comparing']['cuff'][what];limit=q['n']if what=='frames'else max(1,max(trip))
  for j,val in enumerate(trip):
   yy=y+j*22
   bar(x,yy,273,12,'#e5ebf3')
   bar(x,yy,273*val/limit,12,pal[j])
   caption(x+363,yy+12,f'{val:,}',15,600,pal[j],'end')
caption(28,583,'数字按实际三角交线统计。可见性、接触压力和穿透深度需要分别判断。',15,400,'#586783')
T.append('</g></svg>')
p.joinpath('retest.svg').write_text('\n'.join(T)+'\n','utf8')
print('\n'.join(out[8:16]));print('\n'.join(out[-6:]))
