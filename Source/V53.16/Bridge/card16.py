from pathlib import Path
import csv,json,hashlib,numpy as np
R=Path(__file__).resolve().parent
def card():
 q=json.loads((R/'uv16_D1.json').read_text('utf8'))
 b=json.loads((R/'uv16_D1_fields.json').read_text('utf8'))['objects']
 w=np.load(R.parent/'Temp/uvtri.npy')
 a,c=w[:,1]-w[:,0],w[:,2]-w[:,0]
 z=np.abs(a[:,0]*c[:,1]-a[:,1]*c[:,0])*.5
 assert len(z)==q['triangles'] and abs(sum(z)-q['UV_area'])<1e-7
 assert q['source_hash']==hashlib.sha256(next((R.parent/'Blender').glob('*.blend')).read_bytes()).hexdigest()
 with (R/'UV16.csv').open('w',encoding='utf-8-sig',newline='')as f:
  wr=csv.writer(f);wr.writerow(['对象','模型','当前渲染层','坐标层','三角数','退化','负向','越界','面积极小占比','越界面积占比','最小 U','最小 V','最大 U','最大 V'])
  for k,o in sorted(b.items()):
   for lab,layer in o['uv'].items():
    wr.writerow([k,o['name'],o['first'],lab,layer['triangles'],layer['degenerate'],layer['negative_uv'],layer['outside_01'],layer['degenerate_area_share'],layer['outside_01_area_share'],*layer['min'],*layer['max']])
 motion=q['motion_coat'];counts=[]
 for n in ('PMX_UV','KS_Bake16'):
  vals=np.array([r[n] for r in motion.values()])
  counts.append([n,int(vals[:,0].max()),int(vals[:,1].min()),int(vals[:,1].max())])
 print('motion',counts)
 small=z*4096**2<1
 table='<table><tr><th>蓝衣 UV</th><th>单帧退化峰值</th><th>单帧负向范围</th></tr>'+''.join(f'<tr><td>{n}</td><td>{d}</td><td>{i} 至 {j}</td></tr>'for n,d,i,j in counts)+'</table>'
 return f"""<article><h2>灰模 UV 复核　·　D1 正式回读</h2>
<p>F171 对 {q['objects']} 个可见网格、{q['triangles']:,} 个求值三角形检查独立层 KS_Bake16。缺层 {q['missing_bake_uv']}，退化 {q['degenerate']}，翻转 {q['flipped']}，越界 {q['outside']}，相交面积非零的三角形对 {q['overlap_pairs']}。检查采用二维分离轴，排除仅共边或共点的情况。</p>
<p>蓝衣五边面 280 与 1755 及潜在共线处共微调 {q['coat_uv_edits']['count']} 个面角，最大改变量 {q['coat_uv_edits']['max']:.3g}。原 PMX 坐标备份在 C1_PMX_ref。F000–171 逐帧复核如下。</p>
{table}
<p>原渲染用图层保留功能。含退化的对象由 18 降至 {len(q['derived_render']['degenerate'])}，含越界的对象仍有 {len(q['derived_render']['outside'])} 个。原先缺失的 35 个对象已补备用坐标。64 个材质的节点、连线及槽位和 4 张图片内容没有变化。</p>
<p>备用层占单位图集 {q['UV_area']*100:.2f}%。以假设的 4096 方图估算，仍有 {small.sum():,} 个三角形映射面积不足 1 像素，总计占 UV 覆盖面积 {z[small].sum()/z.sum()*100:.3f}%。尚未验证正式图集像素边距、切线或实际烘焙，正式材质前应按部位安排纹理密度。</p></article>"""
if __name__=='__main__':(R/'bridge16.html').write_text(card(),'utf8')
