"""Offline material comparison from the data captured by check15.py."""
from pathlib import Path
from html import escape
import hashlib,csv,json
F=Path(__file__).resolve().parent
read=lambda n:json.loads((F/(n+'.json')).read_text('utf8'))
src=read('originalB1');left=read('B115');right=read('C115');delta=read('changes15')
assert left['sha256']==right['sha256']==hashlib.sha256((F.parent/'Blender'/right['file']).read_bytes()).hexdigest()
parts=right['objects'];old=left['objects']
for d in delta.values():
 assert not any(d[name] for name in ('materials','missing','extra','assignment','render_uv'))
 assert d['identical_image_bytes_and_colorspace']
columns=['key','object','render_uv','layer','triangles','degenerate','degenerate_area_share','outside_01','negative_uv','range_min','range_max']
with (F/'UV15.csv').open('w',encoding='utf-8-sig',newline='')as fd:
 w=csv.writer(fd);w.writerow(columns)
 for key,v in sorted(parts.items()):
  if not v['uv']:w.writerow([key,v['name'],'','',v['triangles']]+['']*6)
  for layer,t in v['uv'].items():w.writerow([key,v['name'],v['first'],layer,t['triangles'],t['degenerate'],t['degenerate_area_share'],t['outside_01'],t['negative_uv'],t['min'],t['max']])
missing=[key for key,v in parts.items()if not v['uv']]
def layer(obj,key,sub=None):
 a=obj[key];uv=a['first']
 return a['dress'][uv][sub]if sub else a['uv'][uv]
def count(k):return sum(bool(v['first'] and v['uv'][v['first']][k])for v in parts.values())
def table(rows):
 z='<div style="overflow:auto"><table style="white-space:nowrap">'
 for i,row in enumerate(rows):
  tag='th'if i==0 else 'td'
  z+='<tr>'+''.join(f'<{tag}>'+escape(str(c))+f'</{tag}>'for c in row)+'</tr>'
 return z+'</table></div>'
def row(key,title,sub=None):
 a=parts[key]
 if not a['first']:return [title,'无',f"{a['triangles']:,}",'—','—','—','—']
 t=layer(parts,key,sub);b=layer(old,key,sub)
 return [title,a['first'],f"{t['triangles']:,}",f"{b['degenerate']:,}",f"{t['degenerate']:,}",f"{t['outside_01']:,}",f"{100*t['degenerate_area_share']:.3f}%"]
def heading():
 return ['分区','渲染 UV 层','C1 三角面','B1 退化','C1 退化','C1 越界','退化区实物面积占比']
rows=[heading()]+[row('Dress',name,q)for q,name in [('upper','白搭上身'),('join','白裙接腰'),('lower','白裙下摆')]]
rows+=[row(k,n)for k,n in [('0940','蓝色外衣'),('0937','翻领'),('0938','袖片 0938'),('0939','袖片 0939'),('Cascade','叠裙'),('0972','人体'),('0973','安全裤'),('Waist','腰衬'),('0538','主要发束'),('Metal','金属装饰')]]
issues=[heading()]+[row(k,v['name'])for k,v in sorted(parts.items()) if not v['first'] or any(layer(parts,k)[i]for i in ('degenerate','outside_01'))]
d=delta['control_to_candidate']
poly='两版求值网格的多边形顶点顺序与连接一致。'if 'polygons'in d and not d['polygons'] else ''
if poly and '0940'in d['topology'] and '0940'not in d['uv_corner']:
 poly+='外衣的面角 UV 保持原值。形变后 Blender 对部分多边形采取了不同的三角切分，蓝衣 PMX_UV 退化三角形数由 1 变 2。建议在烘焙前确定切分对角线，再核对切线。'
elif d['topology']:poly+='外衣求值后的三角形索引与 B1 有差异。应在烘焙前确认分割方式，再复核 UV 和切线。'
a,b=[read('quad_diagnostics_'+tag) for tag in ('B1','C1')]
changed=[j for j in a.keys()&b.keys()if a[j]['loop']!=b[j]['loop']]
if changed==['280'] and b['280']['tris'][1]==[293,2296,292] and b['280']['uv_area'][1]<5e-12:
 poly+=f" 以 Blender 求值后的编号从 0 起算，唯一变化是五边面 280。新增的退化三角形顶点为 293、2296、292，三维面积 {b['280']['mm2'][1]:.3f} mm²。另一个退化面位于五边面 1755，两版均有。"
s=f"""<article><div class="badge">V53.15　/　材质前置检查</div><h1>绘制 UV 仍需单独处理</h1>
<p>F171 站姿，读取已保存工程中可渲染且有三角面的 {len(parts)} 个网格。{len(missing)} 个没有 UV，{count('degenerate')} 个的渲染 UV 层含退化面，{count('outside_01')} 个存在超出 0–1 的三角形。后两项可能重叠。程序纹理或单色小件可按实际着色需求决定是否展开。</p>
{table(rows)}
<p class="note">退化指三角形的 UV 面积小于 5×10⁻¹²。越界指至少一个面角超出 0–1，容差 10⁻⁶。面积占比以当前三维表面积加权。镜像、平铺和控制坐标另核，不将 UV 负方向直接视为错误。</p>
<details><summary style="cursor:pointer;color:#106860">展开全部缺失、退化及越界对象</summary>{table(issues)}</details>
</article><article><h2>本轮实际改动</h2>
<p>{poly}白裙 Panel 保留原值。只调整了白搭 Cut 层用于暗线判断的 71 个面角。该层含大量用于控制缝线的常数区，不适合直接烘焙图案。调整后这一控制层的退化三角形由 {old['Dress']['uv']['Cut']['degenerate']:,} 变为 {parts['Dress']['uv']['Cut']['degenerate']:,}，绘制主通道未因此增加退化。</p>
<p>对照 V53.14 原件、本工程 B1 与 C1，{len(right['mats'])} 个在用材质的节点、连线、分组、关键输入参数及材质槽分配均一致。检查到的 {len(right['images'])} 个图像数据块中，已打包图片的内容和色彩空间在两版相同。对照检查未改写材质。</p>
<p class="notice">进入材质阶段前，先固定要烘焙的三角面，给人体缺失区、安全裤和腰衬补绘制 UV，校正白裙越界与下摆退化区域。保留 Cut 和 V52_Thread 等控制层，贴图绘制单独展开。尚未测试图集重叠、像素边距或引擎切线。</p></article>
<article><h2>材质桥</h2><p>本轮只做前置检查。女管理员与小刻继续用作独立参照，未向基石少女导入角色包，也未执行一键材质移植。后续应以本角色的裁片与材质槽建立映射。</p></article>"""
(F/'bridge.html').write_text(s,'utf8')
print(len(parts),len(missing),count('degenerate'),count('outside_01'),len(right['mats']),len(right['images']),poly)

