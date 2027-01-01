"""Build a side-by-side index from the untouched Cycles renders and bone samples."""
import shutil,hashlib
from report import labels,load,p
S=load('summary')
frames={'wavefull':792,'turnleft':770,'sit32':957,'rise32':951,'speed396':739}
m=['# V39.6 · 独立动作实渲复核','','下表仅检视动作轮廓与动作中途的局部接触。左列为原独立验证副本 D，右列为同机位初测 E。图像均由 Cycles 正交相机输出，未采用局部覆盖。独立片段的座凳及所有原本能看见的衣层均保留。终版袖口和后续内袖预测分开记录。','', '|独立动作|V39.5 D|V39.6 E 初测|','|---|---|---|']
for n,f in frames.items():
 d=f'D_{n}_{f}.png';e=f'E_{n}_{f}.png'
 if n!='speed396':
  src=p.parents[1]/f'v395/arm/hold/final_{n}_{f}.png'
  if src.exists():
   if not (p/d).exists():shutil.copyfile(src,p/d)
   assert (p/d).read_bytes()==src.read_bytes()
 assert (p/d).is_file()and(p/e).is_file()
 m+=[f'|{labels[n]} F{f}|![D {n} F{f}]({d})|![E {n} F{f}]({e})|']
v=S['wavefull']
m+=['','## 挥手、倾角和足底','','完整挥手的左腕最高点由 %.2f mm 变为 %.2f mm。左肩端较同一帧的 D 最多抬升 %.2f mm，故腕高于同侧肩的峰值由 %.2f mm 变为 %.2f mm，保留 %.2f%%。'%(v['D']['wrist_top_L_mm'],v['E']['wrist_top_L_mm'],v['delta_mm']['UpperArm.L']['dz_max'],v['D']['height_L_mm'],v['E']['height_L_mm'],100*v['E']['height_L_mm']/v['D']['height_L_mm']),'','各片段最大躯干角按脊柱根至颈部连线与铅垂方向的夹角计算。两帧鞋底均在地面 ±3 mm，且共有支撑点的包围盒对角线超过 90 mm 时，按这些点的水平位移中位数计入滑移。数值单位为每帧 mm。该指标涵盖鞋底滚动，不能等同于整段脚底漂移。','', '|动作|躯干最大角 D → E|左足有效样本|左足平均 D → E|右足有效样本|右足平均 D → E|','|---|---:|---:|---:|---:|---:|']
for n in frames:
 v=S[n];x=[labels[n],' → '.join(f"{v[t]['trunk_deg']:.2f}°"for t in 'DE')]
 for i in range(2):
  for j in (0,1):
   A=[v[t]['flat_slip_mm'][i][j]for t in 'DE']
   x.append(' → '.join('—'if a is None else str(a)if not j else f'{a:.3f}'for a in A))
 m+=['|'+'|'.join(x)+'|']
m+=['','## 画面观察','','- 挥手 F792 的腕高和上扬轮廓基本一致。左转 F770 中手仍贴近裙身。侧向贴靠是否穿透须结合逐帧网格结果。','- 第二组坐姿 F957 中两手向前抬起，手掌尚未形成完整托靠。起身 F951 中手与裙片分开更清楚。','- 独立变速行走 F739 中画面左侧的手腕与衣边拉开少许，另一侧仍贴近深色拼接裙片。单张完整轮廓无法覆盖前后遮挡，逐帧检测到该片段中手臂仍有 72/73 帧与裙襟相交。','- 此处使用原独立验证动作的输出，发丝惯性未重新烘焙。主片与本组的同编号帧来自不同片段。']
(p/'局部诊断.md').write_text('\n'.join(m)+'\n','utf8')
