from pathlib import Path
import json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
def getgeom(data,name):
 f=data['f'][data['keys'][data['id']]==name];i=int(f.min())
 return data['p'][i:f.max()+1],f-i
def cut(v,f,col):
 t=v[f];t=t[(t[:,:,2].min(1)<1271)&(t[:,:,2].max(1)>1271)]
 r=np.roll(t,1,1);z=(1271-t[:,:,2])/(r[:,:,2]-t[:,:,2]+1e-14)
 line=(t+z[:,:,None]*(r-t))[(z>0)&(z<1)].reshape(-1,2,3)
 line=line[(line[:,:,0].min(1)>36)&(line[:,:,0].max(1)<195)]
 def xy(a):return '%.2f %.2f'%((a[1]+153)*11+40,(144-a[0])*11)
 return '<path d="'+''.join('M'+xy(x)+'L'+xy(y)for x,y in line)+'" stroke="'+col+'" stroke-width="6" fill="none" stroke-linecap="round"/>'
rows={};vvs=[];tlist=[];indices=[259,272,274,279,281]
for tag in ['6d16','3c66']:
 d=dict(np.load(T/f'id541data_{tag}.npz'))
 v,f=getgeom(d,'0940');vvs.append(v);tlist.append(f)
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
 a=[]
 for i,j in [(254,255),(259,272),(272,274),(274,279),(279,281)]:
  x,y=n[(f==i).any(1)&(f==j).any(1)]
  a.append(float(np.degrees(np.arccos(np.clip(x@y,-1,1)))))
 from chestGeo import cp
 q,dist=cp(*getgeom(d,'Dress'),v[indices])
 rows[tag]={'sha':str(d['sha']),'crease_deg':a,'to_dress_mm':dist.tolist(),'median_mm':float(np.median(dist)),'closest_on_dress':q.tolist(),'at':v[indices].tolist()}
print(rows['3c66']['crease_deg'],rows['3c66']['to_dress_mm'])
rows['edges']=[[254,255],[259,272],[272,274],[274,279],[279,281]];rows['points']=indices;rows['method']='F171 closest on Dress, measured in mm. Local unsigned angle between normals of actual evaluated face pair at each specified edge, not a cross-section angle. Z 1271 mm intersection segments in the plate are independent of the five tracked points.'
rows['changed_count']=int((np.linalg.norm(vvs[1]-vvs[0],axis=1)>.0005).sum())
(R/'Audit/side541.json').write_text(json.dumps(rows,indent=2),'utf8')
g='<defs><clipPath id="bbox"><rect width="1160" height="685" x="0" y="0"/></clipPath></defs><g clip-path="url(#bbox)">'
for i in range(1,11):
 g+=f'<path stroke="#dfebed" stroke-width="2" d="M{i*110+40},0V685M0,{i*110}H1160"/>'
g+=cut(*getgeom(d,'Dress'),'#6d849b')+cut(vvs[0],tlist[0],'#c37447')+cut(vvs[1],tlist[1],'#008578')+'</g>'
s="""<!doctype html><html lang=zh><meta charset=utf-8><style>
*{box-sizing:border-box}body{margin:0;background:#f1f5f8;font-family:'Microsoft YaHei UI';font-size:30px;color:#122f43}
header{background:#12334b;color:white;padding:34px 48px 33px}small{color:#bce7de;font:600 27px 'Segoe UI'}b{float:right}
h1{font-size:51px;margin:12px 0 8px}p{font-size:29px;line-height:1.55;margin:0}header p{color:#dbe9ef}
main{padding:26px 36px}section{display:grid;grid-template-columns:1fr 1fr;gap:16px}
strong,article{text-align:center;padding:15px 0;border-radius:10px;background:#e7edf1}strong:last-child{background:#d9eeea;color:#116c60}
figure{margin:0;overflow:hidden;position:relative;border-radius:9px;height:393px;background:#dae2e9}
img{width:100%;height:100%;object-fit:cover}figure.zoom img{width:181%;height:auto;position:absolute;left:-15%;top:-38%}
h2{font-size:32px;margin:22px 0 13px}aside{background:white;border-radius:13px;padding:4px 25px 21px;margin-top:19px}
nav{display:flex;justify-content:space-between;color:#4f6779;font-weight:600;margin-bottom:9px;font-size:27px}
svg{display:block;background:#f9fbfc}article{background:white;margin:19px 0 0;padding:18px 0;font-size:27px}em{font:700 42px 'Segoe UI';display:block;color:#0a7165;margin:4px 0}
footer{color:#425b70;margin-top:24px;font-size:26px;line-height:1.6;border-top:2px solid #c1d2dc;padding-top:18px}
</style><header><small>基石少女　　 V54.1　 /　 B1 局部精修<b>F171　 ·　 3c665ed7</b></small>
<h1>侧胸的三角形凸起</h1><p>以袖标与胸扣对齐截图。蓝衣前片向内收拢，人体与白色内搭保持原形。</p></header>
<main><section><strong>反馈前　·　6d1626b7</strong><strong>本次修正　·　3c665ed7</strong></section>"""
for title,key,css in [('01　斜侧面原色　 /　 约 58°，俯视 21°','side_c',''),('02　同机位灰模局部　 /　 袖标前方','side_g','zoom')]:
 s+='<h2>'+title+'</h2><section>'+''.join(f'<figure class="{css}"><img src="fit_{tag}_{key}.webp"></figure>'for tag in ['old','B1'])+'</section>'
s+='<section>'+''.join(f'<article>{name}<em>{a:.2f} → {b:.2f} {u}</em></article>'for name,a,b,u in [('五点距白色内搭的中位数',rows['6d16']['median_mm'],rows['3c66']['median_mm'],'mm'),('五条边的最大相邻面夹角',max(rows['6d16']['crease_deg']),max(rows['3c66']['crease_deg']),'°')])+'</section>'
s+='<aside><h2>03　侧胸横剖面　 /　 Z = 1,271 mm</h2><nav><span style="color:#c37447">━ 修正前</span><span style="color:#008578">━ 修正后</span><span>━ 白内搭</span><span>每格 10 mm</span></nav><svg viewBox="0 0 1160 685" width="100%">'+g+'</svg><nav><span>← 前胸</span><span>右端接入袖根 →</span></nav></aside>'
s+='<footer>测量点取原凸起上同一组网格顶点，夹角取红圈内五条对应边。剖面按实际三角面求交，保留蓝衣过渡到宽袖的余量。数字来自立姿，未将局部结果外推到整件外衣。</footer></main></html>'
(T/'侧胸修形与横剖面.html').write_text(s,'utf8')
