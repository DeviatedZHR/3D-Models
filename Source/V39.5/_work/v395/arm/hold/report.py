"""Summarise embedded meshes and position changes measured by run.py."""
from pathlib import Path
import numpy as np,json,hashlib
p=Path(__file__).resolve().parent
H={'wavefull':'完整左手挥手','turnleft':'转身','sit32':'坐下','rise32':'起身'}
C={'wavefull':'Bandai Namco Research / dataset-2_wave-left-hand_normal_001.bvh · 0–196','turnleft':'Bandai Namco Research / dataset-2_walk-turn-left_normal_001.bvh · 0–101','sit32':'CMU / 14_32.bvh · 190–454','rise32':'CMU / 14_32.bvh · 560–811'}
pairs={'hair_upper':'主发与双袖、手臂及肩领','face_upper':'脸与双袖、手臂及肩领','hand_clothing':'手掌和前臂与前襟及裙','cuff_clothing':'袖口与前襟及裙','hand_leg':'手掌和前臂与腿及安全层','leg_skirt':'腿、安全层与前襟或裙','chair':'座垫与安全层、腿或裙'}
R=['# V39.5　基础接触检查（加入肘极与分区衣压前）','','试验沿用正式骨架与 PMX 装配。B 为原始转入动作，各自保留完整原样本时间。D 为肩部跟随、袖山应力、支撑足、屈髋及依据本动作重新计算的手部接触控制。未套用主片的二次运动缓存、修补帧或额外风力。这是针对基础重定向与接触控制的外推检查，不能当作成片的补充合格证。','','- 完整挥手使用同一源文件，开端与结尾和主片有重叠。主片裁去的中段才是新增的时间范围。转身与第二组坐起来自其他采集，均未针对这些片段重调参数。','- 挥手与转身使用同名 C 动作的踝 IK。坐起沿用原矮凳高度与支撑脚映射。此处按单条动作检验，不使用原主片坐起片段的时间混合。','- 表中 B → D 为出现任意三角交线的帧数。多个组合的帧可能重合。袖口与皮肤贴靠等正常接触和内层交叠需结合作品画面复核，不能简单相加。手部对象包含前臂。发束仅在完整挥手或腕部靠近颈部时进行包围筛选后测试。转身使用无座椅任务，不检验穿过固定布景。','- 取景固定，同一片段只跟随身体水平位置。静帧为 D 版本模型直接渲染。所有帧的实际几何测量在同名 JSON 内。','','|动作|帧数|发附近|面附近|手与裙|袖口与裙|手与腿|腿与裙|座垫|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
m={};info=[]
for n,title in H.items():
 if not (p/(n+'.json')).exists():continue
 data=json.loads((p/(n+'.json')).read_text())
 r=data['summary'];v=m[n]=dict(r)
 a,b=r['B'],r['D'];S=[]
 for key in pairs:
  S.append(str(a['contacts'].get(key,0))+' → '+str(b['contacts'].get(key,0)) if key!='chair'or n.endswith('32') else '—')
 R.append('|'+title+'|'+str(r['count'])+'|'+'|'.join(S)+'|')
 d0,d1=[np.array([k['j']for k in data[t].values()])for t in 'BD']
 delta=np.linalg.norm(d0-d1,axis=-1)
 v['delta_rms_mm']=np.sqrt((delta**2).mean(0)).round(5).tolist()
 v['all_contacts']={}
 for side in ['B','D']:
  cuts={k:np.array([int(f)for f,line in data[side].items() if line['cuts'].get(k,0)>0])for k in pairs}
  def fmt(arr):
   if not len(arr):return {'count':0}
   s=np.split(arr,np.where(np.diff(arr)>1)[0]+1)
   return dict(count=len(arr),longest_frames=int(max(map(len,s))),frame_ranges=[[int(q[0]),int(q[-1])] for q in s])
  v['all_contacts'][side]={k:fmt(q) for k,q in cuts.items()}
 info+=['','## '+title,'',f"{C[n]}，Blender {r['first']}–{r['last']} 帧，24 fps。",'',f"双腕相对 B 的平均位置改变量为左 {r['delta_avg_mm'][0]:.2f}、右 {r['delta_avg_mm'][1]:.2f} mm，最大为左 {r['delta_max_mm'][0]:.2f}、右 {r['delta_max_mm'][1]:.2f} mm。"]
 if n=='wavefull':
  info += [f"左腕高于肩关节的峰值 {a['height']:.1f} → {b['height']:.1f} mm。此量随肩端位置改变，不能直接解释为腕部抬高。"]
 if n.endswith('32'):
  info += [f"骨盆至颈部连线在世界矢状面内的最大前倾角 {a['trunk']:.1f}° → {b['trunk']:.1f}°。"]
 info += [f"最低鞋底高度，左 {a['foot_min'][0]:.1f} → {b['foot_min'][0]:.1f} mm，右 {a['foot_min'][1]:.1f} → {b['foot_min'][1]:.1f} mm。"]
 for ff in sorted(p.glob(n+'_*.png')):info+=['',f'![{title} {ff.stem.split("_")[-1]}]({ff.name})']
R+=info+['','## 复算','','使用 Blender 5.3.1 以关闭自动执行的后台模式运行 run.py，双横线后传入未修正的 B.blend 路径，生成四个独立的检查副本及测量 JSON。必要时可在路径后添加 wavefull、turnleft、sit32 或 rise32 选择子集。render.py 单独读取这些副本输出图像，最后由系统 Python 执行 report.py 更新索引。输入文件与脚本需保持原目录结构。','']
(p/'README.md').write_text('\n'.join(R),'utf8')
(p/'summary.json').write_text(json.dumps(m,indent=1,ensure_ascii=False),'utf8')
print('\n'.join(line for line in R if line.startswith('|')))
