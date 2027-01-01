from pathlib import Path
import json,numpy as np,hashlib
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R=Path(__file__).resolve().parents[1];A=R.parent/'V54'
def atlas(k,old):
 if old:
  f=np.load(A/'Temp'/f'{k}.npz')['idx'];v=np.load(A/'Temp'/f'{k}_atlas.npy')
 else:
  f=np.load(R/'Temp'/f'clothFormal_{k}.npz')['idx'];v=np.load(R/'Temp'/f'clothUV_{k}.npz')['uv']
 xy,ii=np.unique(v,axis=0,return_inverse=True);idx=ii.ravel()[f]
 g=coo_matrix((np.ones(idx.size),(idx.ravel(),np.roll(idx,-1,1).ravel())),shape=(len(xy),len(xy)))
 n,labels=connected_components(g,directed=False)
 cols=['#32567c','#46749d','#82a4ba','#4e668f','#265170'] if old else ['#10816d','#43a78e','#71b8a3','#0f6d63','#225d62']
 tr=labels[idx[:,0]]
 ans='<svg viewBox="0 0 600 600"><rect width="600" height="600" fill="#f1f4f7"/>'
 pts=xy.copy();pts[:,1]=1-pts[:,1];pts=pts*596+2
 for j,c in enumerate(cols):
  lines=''.join('M%.2f,%.2fL%.2f,%.2f %.2f,%.2fZ'%tuple(q.ravel())for q in pts[idx[tr%len(cols)==j]])
  ans+=f'<path stroke="{c}" fill="{c}" stroke-width=".48" d="{lines}"/>'
 edges=np.sort(np.stack([idx,np.roll(idx,1,1)],2).reshape(-1,2),1);uniq,c=np.unique(edges,axis=0,return_counts=True)
 line=''.join('M%.2f,%.2fL%.2f,%.2f'%tuple(q.ravel())for q in pts[uniq[c==1]])
 ans+=f'<path fill="none" stroke="#24435a" stroke-width=".59" d="{line}"/></svg>'
 return f'<div class="box"><h2>{"A1" if old else "B1"}<b>{n} 岛</b></h2>{ans}</div>'
html="""<!DOCTYPE html><meta charset="UTF-8"><style>
*{box-sizing:border-box}body{margin:0;background:#edf3f5;color:#17354a;font:32px/1.48 'Microsoft YaHei UI';font-variant-numeric:tabular-nums}header{display:flex;align-items:center;justify-content:space-between;background:#15354a;color:#fff;padding:26px 46px}header strong{font-size:49px}header span{color:#b9e8dd}main{padding:22px 40px;}section{display:grid;grid-template-columns:1fr 1fr;gap:20px}h2{display:flex;justify-content:space-between;font-size:33px;margin:0 0 13px;color:#244d77}.box:last-child h2{color:#086f5e}.box{padding:17px 35px 26px;background:#fff;border-radius:16px}svg{display:block;width:100%;height:586px}
h3{font-size:37px;display:flex;align-items:center;justify-content:space-between;margin:12px 0}small{font-size:29px;font-weight:400;color:#476576}article{padding:20px 30px;background:white;margin:26px 0 0;border-radius:16px}article h3{margin:0;}table{border-collapse:collapse;width:100%;font-size:31px}td,th{padding:12px 2px;border-bottom:1px solid #d2dfe5;text-align:right}td:first-child,th:first-child{text-align:left}td:nth-child(3),td:nth-child(5){color:#077363;font-weight:700}p{font-size:28px;color:#4c6273;margin:16px 0 8px}footer{font-size:28px;margin:16px 0;color:#446176}
</style><header><strong>织纹展开与动态采样</strong><span>基石少女　 /　 V54.1</span></header><main>"""
checksum=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()[:8]
angles=json.loads((R/'Audit/cloth541grain.json').read_text('utf8'))
for k,label,cap in [('Dress','白搭连裙','纱距　0.781 → 0.620 mm'),('0940','深蓝外衣主片','纱距　1.047 → 0.810 mm')]:
 cap='经向偏角 P95　%.2f° → %.2f°　　　'%(angles[k]['A1']['quantiles_50_90_95'][-1],angles[k]['B1']['quantiles_50_90_95'][-1])+cap
 html+='<h3>'+label+'<small>'+cap+'</small></h3><section>'+atlas(k,True)+atlas(k,False)+'</section>'
html+='<article><h3>亚像素横移　·　织纹亮度误差<small>时间残差 RMS　/　越低越稳定</small></h3><table><tr><th>视野 / 像素</th><th>白搭 A1</th><th>白搭 B1</th><th>蓝衣 A1</th><th>蓝衣 B1</th></tr>'
d=json.loads((R/'Audit/cloth541phase.json').read_text())
for a,b in [(2070,660),(1790,1200),(420,1000),(133,1000)]:
 html+=f'<tr><td>{a} mm / {b} px</td>'+''.join('<td>%.3f%%</td>'%d[k][t][f'{a}mm_{b}px']['phase_rms_percent']for k in ['Dress','0940']for t in ['A1','B1'])+'</tr>'
html+='</table><p>F171 正面各抽样 384 次。横移 1 像素取 12 个相位，比较单点与像素内 8 × 8 采样均值的亮度差。仅测织纹信号，不含光影、遮挡、整帧降噪。</p></article><footer>B1　'+checksum+'　｜　F171 经向偏角按曲面面积加权。白搭计入新增袖窿。</footer></main>'
(R/'Temp/cloth541plate.html').write_text(html,'utf8')
