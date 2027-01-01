from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
data=json.loads((p/'dynamics.json').read_text('utf8'))
source=p.parent/'master.blend'
sha=hashlib.sha256(source.read_bytes()).hexdigest()
a=json.loads((p/'master_contact.json').read_text('utf8'))
T=[str(t)for t in range(701,1161)]
d=a['samples']
def count(name,frames=T):
 return sum(d[f][name]>0 for f in frames)
def peak(j,seq,idx=0):
 x=[(abs(data['travel_mm'][f-701][j][idx]),f)for f in seq];q,t=max(x)
 return f'{q:.3f} mm（F{t}）'
def find(name):
 t=[int(f)for f in T if d[f][name]]
 return f'{len(t)} 帧，范围 F{min(t)}—F{max(t)}，峰值 {max(d[str(f)][name]for f in t)} 对三角面' if t else '0 帧'
main=f"""V39  |  领巾、蓝缎与双侧阔袖
个人本地技术复核。宁嗲我叫那路多的原 PMX《白毛少女》及既有改模资料沿用原署名与使用限制。

运行方式
使用同一份 V39 基础动作工程和 wind.py。sim.py 中 apply(s,env) 应放在生成流程中、导入其他动画缓存前后按主流程顺序调用一次，不能在已经写入 V39 衣饰缓存的成片工程上重复叠加。env['cached']=False 时，在 Blender 求值后的骨骼和裁片运动上重新积分，并把结果写入 trim/dynamics.json 及 12 个相对形态键的动画曲线。env['cached']=True 时，直接读取同一份结果，快速恢复。变更基准姿态、风函数、帧率或参数后须重新计算。最终工程播放依赖保存在工程内的曲线，无需逐帧启动 Python。以 24 fps 采样，关键帧间线性插值，避免超过接触约束。

物理含义
使用材料局部空间的一阶弯曲近似。领巾左右叶、蓝缎、两个袖口分别保留两个自由度。对每个部件，使用末端加权质心估算惯性加速度，刚性胸骨或前臂坐标系随骨骼旋转。用重力相对初始 A 姿势预应力平衡的增量、惯性和风压驱动。由 m·x″ + 2ζ√(mk)·x′ + k·x = F 计算运动，每帧 8 次半隐式欧拉积分。空气力为 0.61 CdA |u|u，u 是环境给定的风速。数值在物理近似上做过视觉标定，未测量真实布料。风力未对周围复杂遮风求解。袖根、锁扣和胸针区域保留固定支撑，柔性区由径向间距和长轴距离决定。伸展上限和三角面接触投影限制蓝缎对前襟与袖口的交叠；两侧长袖另各有一个随内袖压迫触发的局部让位通道，使用二分搜索与双向时间包络。该让位是接触修正，不是风力摆动。未对整套衣装做布料有限元或全局自碰撞。

dynamics.json
按帧由 701 至 1160 排列。params 各列为质量 kg、刚度 N/m、阻尼比、惯性倍率、重力倍率、有效 CdA 平方米、侧向与前后限位毫米。travel_mm 是五组弯曲模态的两轴位移系数，实际顶点位移还乘以各点形函数并经过原装蒙皮。lining 是左右白内袖对蓝色长袖的让位强度，乘 6.6 mm 得到径向校正幅值上限。contact 是模态求解阶段的候选数，依次为左校正前后、右校正前后、蓝缎校正前、蓝缎对开襟/内裙/领巾校正后，最终结果须看重开后的 master_contact.json。
"""
for j,part in enumerate(['右领叶','左领叶','蓝缎','袖口 L','袖口 R']):
 main+=f"  {part}　微风段侧弯峰值 {peak(j,range(1066,1115))}，全片前后弯峰值 {peak(j,range(701,1161),1)}。\n"
main+=f"""
最终重开与回归
qa.py 作为 Blender 后台脚本，-- 后传入 master.blend 路径。被检文件 SHA-256 为 {sha}
master_contact.json 的 parts 数组标识对象，samples 中的 i-j 表示相应帧在两件物体之间以 BVH 检出的候选三角面交点对数。该计数不能代表穿入深度或画面可见度。主动作逐帧测 F701—1160，另测 F1、161、169。不同材质的缝合点、装饰底座嵌装亦会造成命中。未审查自交及未列出的对象配对。以下统计均限本次采样。
  两侧拇指独立旋转 20°，每侧三个局部轴，受检袖口与袖件最大位移 {max(a['thumb20mm'].values()):.6f} mm。
  肩缝边 289，F701 为 {a['edge289mm']['701']:.6f} mm，F727 为 {a['edge289mm']['727']:.6f} mm，F1160 为 {a['edge289mm']['1160']:.6f} mm。
  F1160 对比 F701，{len(a['parts'])} 个网格最大顶点偏差 {max(a['final_vs_701_mm']):.7f} mm。
  同一动作的 V38 原始手部测试在 F701—980 期间左、右袖共检出 200、228 帧，有任一侧命中共 232 帧。见 v38_pair.json。
  V39 左右内袖/长袖交线 F701—980 各 {count('7-9',T[:280])}、{count('11-13',T[:280])} 帧，F701—1160 各 {count('7-9')}、{count('11-13')} 帧。
  蓝缎/开襟 F959、960、961 的三角面对计数分别为 {d['959']['5-1']}、{d['960']['5-1']}、{d['961']['5-1']}。
  蓝缎/开襟全段 {find('5-1')}。ribbonContactRestZmm 对应交叠三角面在 A 姿势下的 Z 范围。蓝缎末端约 1056 mm，固定根部靠近胸针上方约 1246—1285 mm。根部不做额外摆动。
"""
for key,title in [('8-5','左阔袖/蓝缎'),('12-5','右阔袖/蓝缎'),('8-15','左阔袖/手'),('12-16','右阔袖/手'),('7-15','左内袖/手'),('11-16','右内袖/手'),('8-9','左阔袖/长袖'),('12-13','右阔袖/长袖'),('5-4','蓝缎/左领叶'),('5-3','蓝缎/右领叶'),('4-3','领叶之间'),('4-6','左领叶/胸针'),('5-6','蓝缎/胸针'),('8-10','左阔袖/袖箍'),('12-14','右阔袖/袖箍')]:
 main+=f'  {title}　{find(key)}。\n'
(p/'README.txt').write_text(main,encoding='utf-8-sig')
print(main[main.index('  两侧拇指'):])


