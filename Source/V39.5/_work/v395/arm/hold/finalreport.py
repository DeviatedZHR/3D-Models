"""Render independent holdout audit Markdown after finalrenders.py."""
from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parent
ns={'__file__':str(p/'report.py')}
src=(p/'report.py').read_text('utf8').replace("(n+'.json')","('final_'+n+'.json')").replace("p.glob(n+'_*.png')","p.glob('final_'+n+'_*.png')").replace('D 为肩部跟随、袖山应力、支撑足、屈髋及依据本动作重新计算的手部接触控制。','D 为肩部跟随、袖山应力、支撑足、屈髋、双手接触控制、旋转肘极向量与分区袖筒及裙片响应。').replace("p/'summary.json'","p/'final_summary.json'").replace("p/'README.md'","p/'final.md'")
src=src.replace('基础接触检查（加入肘极与分区衣压前）','留出动作外推复测')
exec(src,ns)
D=ns['m']
stats=[]
def pairhits(data,k):return sum(d['cuts'].get(k,0)for d in data.values())
def mm(v):return f'{v:.2f}'
for n,t in ns['H'].items():
 old=json.loads((p/(n+'.json')).read_text('utf8'))
 new=json.loads((p/('final_'+n+'.json')).read_text('utf8'))
 s=new['summary'];a=np.array([d['j']for d in new['B'].values()]);b=np.array([d['j']for d in new['D'].values()]);c=np.array([d['j']for d in old['D'].values()])
 s0=D[n]
 cmp=s0['pair_hits']={k:[pairhits(data,k)for data in [new['B'],old['D'],new['D']]]for k in ns['pairs']}
 cmp['arm_panel_total']=[x+y for x,y in zip(cmp['hand_clothing'],cmp['cuff_clothing'])]
 s0['frame_step_peak_mm']={k:np.linalg.norm(np.diff(x,axis=0),axis=-1).max(0).round(4).tolist()for k,x in [('B',a),('D',b)]}
 s0['accel_discrete_peak_mm']={k:np.linalg.norm(np.diff(x,axis=0,n=2),axis=-1).max(0).round(4).tolist()for k,x in [('B',a),('D',b)]}
 s0['wrist_peak_z_mm']=[float(X[:,0,2].max())for X in (a,b)]
 s0['wrist_delta_after_elbow_max_mm']=np.linalg.norm((c-b)[:,:2],axis=-1).max(axis=0).tolist()
 s0['elbow_delta_after_elbow_max_mm']=np.linalg.norm((c-b)[:,4:6],axis=-1).max(axis=0).tolist()
 stats.append('|'+t+'|'+' / '.join(mm(x) for x in s0['elbow_delta_after_elbow_max_mm'])+'|'+' / '.join(mm(x)for x in s0['wrist_delta_after_elbow_max_mm'])+'|'+'|'.join(' → '.join(map(str,cmp[k]))for k in ['hand_clothing','cuff_clothing','arm_panel_total','leg_skirt'])+'|')
h=json.loads((p/'final_hair_depth.json').read_text('utf8'))if (p/'final_hair_depth.json').exists()else {}
rows=[(d['peak_projected_mm'],f,d['mesh'])for f,ls in h.items()for d in ls]
remarks=['## 独立接触检查','','|动作|肘端补偿最大位移，左 / 右 mm|腕端随肘补偿最大位移，左 / 右 mm|手及前臂与裙、襟|阔口袖筒与裙、襟|手臂及阔口袖筒合计|腿和安全层与裙、襟|','|---|---:|---:|---:|---:|---:|---:|']+stats
remarks+=['','后四列交线计数依次为 B、基础接触控制、加入肘部与衣压响应后。数字是所有采样帧相交三角形对数的合计，受网格密度影响，不能解释为深度或持续时间。两列位移只比较后两步。','']
if rows:
 value,frame,name=max(rows)
 remarks+=[f'完整挥手复测，发束相交帧中，{name} 在 F{frame} 的接触三角形顶点对最近发面法线负向投影最大值约 {value:.2f} mm。开放发片的法线投影只表明局部相对位置，不能理解为封闭实体穿透深度。','']
remarks+=['## 复算','','保留原工程目录关系。以下 Blender 脚本用 5.3.1 后台、禁自动运行，每次在双连字符后传入脚本参数。','','`inputs.sha256` 是首轮启动前的快照，`modules.sha256` 记录本轮复测法线、局部控制与衣压求解脚本。','','1. run.py 后传未修正 B.blend 路径，从源动作逐帧重算。第一轮手部控制器在试验期间有版本更新，若需精确重放本次手腕通道，改用 replay.py 配合同目录的 hands_*.json。','2. 运行 extras.py 重算肘部与采样网格，用系统 Python 执行 applyext.py 求解袖口与裙片受压，再运行 extverify.py 生成四份独立校验工程，并重开重新测量。后三者均无需额外参数。','3. 运行 finalrenders.py 生成抽帧与发面检查，再用系统 Python 执行 finalreport.py 汇总。原流程中 render.py、report.py 分别生成未加肘部与衣料受压的中间对照。','']
stats0=['## 运动保真','','|动作|左腕最高点 mm|左肘相邻帧最大步长 mm|右肘相邻帧最大步长 mm|','|---|---:|---:|---:|']
for n,t in ns['H'].items():
 d=D[n]
 stats0+=['|'+t+'|'+' → '.join(mm(x)for x in d['wrist_peak_z_mm'])+'|'+'|'.join(' → '.join(mm(d['frame_step_peak_mm'][u][j])for u in ('B','D'))for j in (4,5))+'|']
stats0+=['','最高点为腕骨在场景竖直轴上的绝对高度。肘步长取相邻帧的关节中心欧氏距离，前后两项均按 B → D 排列。','']
crit=stats0+['## 画面复核','','- 全部 345 帧均重开工程逐帧取样。每条另有两张 320×452 的 Cycles 静帧，供检查明显姿态和衣料问题，无法替代连续渲染。','- 挥手 F746 和 F792 保有过头幅度。F792 指向的袖山内侧发片接触被上臂遮挡，不能凭正面图判为消除。另有腿和裙片交线在 F707–708、848–858 新出现。','- 左转 F728 仍有前片受压，F770 手臂回到躯干旁。腿和衣料的交线最长连续 14 帧，发生于 F758–771。','- 另一组坐下 F925、起身 F951 均可见白色前裙片翘起。坐下 F957 和起身 F942 的手掌尚未自然承托在腿上。该动作仍需匹配手掌、裙面和坐垫，不能视作验收通过。','','## 验收边界','','该组未单独调参。完整挥手与主片共用源采集，新增部分是主片未使用的挥手中段。左转及 14_32 为另一次采集。试验在肘向求解后重新计算袖筒与裙片受压，不搬用主片的逐帧支撑校正、手部释放曲线、发梢或衣料动力学缓存，结果适用于这些局部接触模块，不代表主片全部后处理。','','转身时腿与衣料的相交帧增多，分区衣压不能解决转身时的裙片活动量。全程接触不说明全程均有严重外露，也不能据此认定贴合。坐起要结合手指、袖筒和裙面复核。','']
raw=(p/'final.md').read_text('utf8').split('## 复算')[0]+'\n'.join(crit)
(p/'final.md').write_text(raw+'\n'.join(remarks),'utf8')
(p/'final_summary.json').write_text(json.dumps(D,indent=1,ensure_ascii=False),'utf8')
print(*stats,sep='\n')
