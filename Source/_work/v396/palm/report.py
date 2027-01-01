"""Summarise the 7 contact patches on fixed evaluated vertex IDs. Run in ordinary Python after the two Blender passes."""
import sys,json,numpy as np,csv
from pathlib import Path
root=Path(__file__).parent
tag=sys.argv[1]if len(sys.argv)>1 else 'E'
def load(n):return json.loads((root/('zones_'+n+'.json')).read_text('utf8'))
p=[load(n)for n in ['D',tag]];x,y=p
assert x['vertices']==y['vertices'] and x['parts']==y['parts']
frames=sorted(int(f)for f in set(x['frames']).intersection(y['frames']))
assert frames==list(range(min(frames),max(frames)+1))
def get(k,f,i,field):return np.array(p[k]['frames'][str(f)][i][field])
def gap(k,t,i):return get(k,t,i,'gap')
def cuts(k,t,i):return get(k,t,i,'cut_pairs')
def zone(k,t,i):return get(k,t,i,'cut_touching_vertices')
def spans(t):
 t=np.unique(t)
 batches=np.split(t,np.where(np.diff(t)>1)[0]+1)
 return '、'.join(('F%d'%b[0]if len(b)==1 else 'F%d–%d'%(b.min(),b.max()))for b in batches if len(b))or '无'
def framehits(k,field):
 return [t for t in frames if any(cuts(k,t,i)[field]>0 for i in 'LR')]
def fstats(k,t1,t2):
 fs=[f for f in frames if t1<=f<=t2]
 def g(i):return np.array([gap(k,t,i)for t in fs])
 arm=[];root=[];finger=[];allcuts=[];arr={}
 for i in 'LR':
  z=g(i);foot=np.array([zone(k,t,i)[2:,:].sum(0)>0 for t in fs])
  ids=[0,1,2,3,4,5,6];hascontact=z[:,:,4]>=.03
  # stricter proxy for near support. Require no intersecting triangle touching that patch.
  both=hascontact&(~foot[:,ids]);thumbmark=both[:,2]
  arr[i]={'median_min_mm':np.median(z[:,:,0],axis=0).round(3).tolist(),
          'median_p10_mm':np.median(z[:,:,1],axis=0).round(3).tolist(),
          'clean_near_frames':both.sum(0).tolist(),
          'near_root_or_palm':int(both[:,:2].any(1).sum()),
          'near_four_digits':int(both[:,3:7].any(1).sum()),
          'near_combined':int((both[:,:2].any(1)&both[:,3:7].any(1)).sum()),
          'near_any':int(both.any(1).sum()),
          'patch_cuts':foot.sum(0).tolist(),
          'min4digits_median_mm':round(float(np.median(z[:,3:,0].min(1))),3)}
 return arr
names=['掌根','掌心','拇指','食指','中指','无名指','小指']
out=[];add=out.append
def table(h,rows):
 add('| '+' | '.join(h)+' |');add('|'+'|'.join(['---']*len(h))+'|')
 for row in rows:add('| '+' | '.join(map(str,row))+' |')
 add('')
add('# 基石少女 V39.6 · 双手接触专项复测\n')
add('以最终 D 的手指和手掌形状为基准。左右均按角色自身，D → '+tag+' 的两组数据使用相同编号的细分后网格顶点。统计 F%d–%d，共 %d 帧。\n'%(frames[0],frames[-1],len(frames)))
add('## 1. 人体交线和衣片交线\n')
cols=['检查对','D 帧数','D 三角形对','新版帧数','新版三角形对']
rows=[];summary={}
for m,name in enumerate(['大腿','安全内层','挂颈内裙','深色侧裙','蓝色外套','双手相互']):
 rec=[]
 for k in range(2):
  a=np.array([sum(cuts(k,f,i)[m] for i in 'LR') if m<5 else p[k]['frames'][str(f)]['mutual']for f in frames]);rec.extend([int((a>0).sum()),int(a.sum())])
 rows.append([name,*rec]);summary[name]=rec
table(cols,rows)
for k,n in enumerate(['D',tag]):
 add('**'+n+'**　手/前臂与腿或内层发生交线的时段为 '+spans(framehits(k,0)+framehits(k,1))+'。双手或前臂相交的时段为 '+spans([f for f in frames if p[k]['frames'][str(f)]['mutual']])+'。\n')
wf=root/('witness_'+tag+'.json')
if wf.is_file():
 w=json.loads(wf.read_text('utf8'));rows=[]
 add('### 右手接近大腿 · F1079–1088')
 add('逐帧查询新版右手和前臂全体 21,949 个细分顶点到大腿和贴身内层三角面的最近距离。单位 mm。网格顶点到面的距离是面到面最小值的上界，不能单独用于排除穿透。请结合完整三角形交线读取。\n')
 for f in range(1079,1089):
  z=w[str(f)]
  rows.append(['F%d'%f,cuts(0,f,'R')[0],z['Rleg'][0],z['Rleg'][1],cuts(0,f,'R')[1],z['Rsafe'][0],z['Rsafe'][1]])
 table(['帧','腿 D 交线','腿新版交线','新版距腿','内层 D 交线','内层新版交线','新版距内层'],rows)
 summary['right_witness']=rows
add('## 2. 坐稳 F965–1021\n')
add('每格按 D → 新版。最小距离取该区每帧最低值，再取 57 帧中位数。近接帧要求至少 3% 的该分区顶点离衣片小于 5 mm，且没有衣片交线三角形触及本分区。下列近接不等同于实际作用力。\n')
stat=[fstats(k,965,1021)for k in range(2)]
summary['seat']=stat
rows=[]
for i,name in zip('LR','左右'):
 for j,a in enumerate(names):
  def value(key,fmt='%.1f'):
   return ' → '.join(fmt%s[i][key][j]for s in stat)
  rows.append([name+a,value('median_min_mm'),value('median_p10_mm'),value('clean_near_frames','%d'),value('patch_cuts','%d')])
table(['角色侧','最近 / mm','区域 P10 / mm','无相交近接帧数','接触交线帧数'],rows)
for i,name in zip('LR','左右'):
 add(name+'手在掌根或掌心与至少一枚非拇指的指腹同时满足近接条件的帧数为 '+' → '.join(str(s[i]['near_combined'])for s in stat)+' / 57。非拇指指腹离裙面最近距离的中位数为 '+' → '.join('%.1f'%s[i]['min4digits_median_mm']for s in stat)+' mm。\n')
add('## 3. 引入与释放\n')
add('以下三列为掌根、掌心和四指指腹最近点，单位 mm，格式 D → 新版。末列为发生交线的分区。空白用 — 表示。交线区的近零距离不能解释为贴合。\n')
rows=[]
for f in [802,844,895,915,920,930,944,950,962,975,990,1000,1021,1029,1035,1040,1046,1050,1055,1058,1060,1062,1065,1068,1073,1079,1084,1088,1090]:
 if f not in frames:continue
 for i,n in zip('LR','左右'):
  def measure(j):return ' → '.join('%.1f'%np.min(gap(k,f,i)[j,0])for k in [0,1])
  ids=np.where(zone(1,f,i)[2:].sum(0)>0)[0]
  rows.append(['F%d %s'%(f,n),measure(0),measure(1),measure(slice(3,7)), '、'.join((names+['手部其他','前臂'])[j]for j in ids)or '—'])
table(['帧 / 手','掌根','掌心','四指','新版衣片交线区'],rows)
for i,n in zip('LR','左右'):
 for k,ver in enumerate(['D',tag]):
  q=[]
  for f in frames:
   if not 1022<=f<=1094:continue
   m=zone(k,f,i)[2:].sum(0)[:7]==0
   if np.any((gap(k,f,i)[:,4]>=.03)&m):q.append(f)
  add('**'+ver+' · '+n+'手**　起身过渡至少一个手掌或指腹分区满足无交线近接的区间为 '+spans(q)+'。\n')
add('## 4. 复现、口径和边界\n')
add('在 Blender 5.3 后台分别对已保存的工程运行 zones.py。参数依次为工程绝对路径、代号、起止帧。先 D 后新版，再以普通 Python 运行 report.py 并传入新版代号。zone_ref.npy 保存了 D 版手部两侧各 21,949 个细分顶点的分区标签。\n')
add('D 的 F1000 用于取腕骨和末节骨局部坐标。掌根、掌心分别选腕骨轴向 3–33、33–74 mm 的掌侧法线区。指腹用每指末节骨局部圆柱及屈曲侧法线筛选，保留末梢弧面。超出此范围的中节、甲面、指节和手背合计为其他手部。腕横切面近侧归为前臂。阈值和法线筛选是接触分区的近似，不等同于人工标注的解剖边界。\n')
add('每一侧的筛选点数如下。\n')
table(['手',*names],[[h,*x['vertices'][a][:7]]for a,h in enumerate('左右')])
add('距离从分区每个网格顶点查询三件主要衣片上的最近三角面，取无符号最小欧氏距离。距离不区分布料正反面，数值接近零时务必对照交线。分区顶点密度不同，采样比例不等于实际受力面积。交线以完整手/前臂三角面做检测，交线三角形任一角点位于分区就算触及该区，因此相邻分区可能同时计数。内部衣片交线与正面可见穿模分别统计，未将本表直接换算为视觉穿模量。没有假设整掌受力、摩擦力或掌面与布纹无滑移。仅采样整数帧。\n')
add('动作校正使用按姿态、衣片和身体投影距离变化的腕部位移及旋转、指节屈曲和双手错层。V39.5 的既有片段修正仍作为输入。重新计算第一层可运行 final.py 中 apply(scene,start,end)，不传缓存。已确认的主片可传入 controls.npz 回放。替换动作或修改输入后需重新求解。')
add('\n第二层针对衣物受压后掌面悬空的问题，在腕部已接近水平、屈髋且掌心位于腿上方时启用。seat.py 向候选裙襟投射取样点，尝试小范围俯仰、滚转及竖直沉降，按掌根、掌心与指腹的间距选择结果。seat_soft.py 随下降速度削减最多 1.24 mm 的沉降量，得到 soft.npz。本片内额外下降峰值左 10.38、右 10.62 mm，腕角变化峰值左 6.06°、右 10.30°。释放拖尾按近接强度平滑退出。该层不作用于挥手和行走。')
add('\nF940–1045 另检查了候选衣装加载沉降层后指关节与手指相互交叠。以手腕局部轴距 55 mm 以远的手部三角形组成子网格，用 BVH 自交并剔除共享顶点的邻接面。两侧均未检出非相邻手指三角形交线。这项补测使用 softcheck.py，数据见 zones_soft.json。它未覆盖掌根与腕部的自身交线。')
(root/'Palm.md').write_text('\n'.join(out),'utf-8')
(root/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1,default=int),'utf-8')
with (root/'trace.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['frame','variant','hand','patch','min_mm','p10_mm','median_mm','share_lt3','share_lt5','cut_leg_vertices','cut_inner_vertices','cut_skirt_vertices','cut_side_vertices','cut_coat_vertices','world_X_mm','world_Y_mm','world_Z_mm'])
 for t in frames:
  for k,ver in enumerate(['D',tag]):
   for i in 'LR':
    d=p[k]['frames'][str(t)][i]
    for j,a in enumerate(names):w.writerow([t,ver,i,a,*d['gap'][j],*[r[j]for r in d['cut_touching_vertices']],*d['world_mm'][j]])
print(summary['大腿'],summary['安全内层'],summary['双手相互'])
