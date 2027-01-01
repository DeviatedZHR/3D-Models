"""Reproduce UV topology proof from V52.7 or the V52.6 P2 input.
Blender -b -P Tools/alloy_evidence.py [-- preview]
Only the chart and optional stats in Temp are written. Never saves a scene.
"""
import bpy,sys,hashlib,json
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'Tools'))
import alloy
demo='preview'in sys.argv
path=next(((D.parent/'V52.6' if demo else D)/'Blender').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
def find(key):
 s=next(s for s in bpy.data.scenes if s['trial']==key)
 return next(o for o in s.objects if o.get('id524')=='Metal')
def extract(o):
 m=o.data;z=np.empty((len(m.loops),2),'f');m.uv_layers['PMX_UV'].data.foreach_get('uv',z.ravel())
 ff=[(int(m.attributes['H21_part'].data[f.index].value),list(f.loop_indices))for f in m.polygons]
 ids=np.array([v for k,ii in ff if k!=0 for v in ii]);it=np.array([v for k,ii in ff if k==0 for v in ii])
 m.calc_loop_triangles();tri=np.array([list(t.loops) for t in m.loop_triangles if m.attributes['H21_part'].data[t.polygon_index].value!=0])
 p,q,r=z[tri].astype(float).transpose(1,0,2);q-=p;r-=p
 a=np.abs(q[:,0]*r[:,1]-q[:,1]*r[:,0])*.5
 st=dict(uv_sha256=hashlib.sha256(z.tobytes()).hexdigest(),arch_uv_hash=hashlib.sha256(z[it].tobytes()).hexdigest(),non_arch_faces=sum(k!=0 for k,ii in ff),non_arch_triangles=len(a),zero_area=int((a<1.e-10).sum()),area=float(a.sum()),nuv=len(np.unique(z[ids],axis=0)))
 return z,ff,z[ids],st
ob=find('RP2');old=extract(ob)
if demo:alloy.finish(ob,'chart')
else:ob=find('RR2')
new=extract(ob)
a,b=old[-1],new[-1]
assert a['arch_uv_hash']==b['arch_uv_hash'] and a['zero_area']==15396 and b['zero_area']==0
if not demo:
 for code in ('RQ1','RQ2','RQ3','RR1','RR3'):assert all(abs(n-b[k])<1.e-10 if isinstance(n,float) else n==b[k] for k,n in extract(find(code))[-1].items())
(D/'Temp').mkdir(exist_ok=True)
(D/'Temp/alloy-report.json').write_text(json.dumps({'source':path.name,'input':a,'output':b},indent=1),'utf8')
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1070" viewBox="0 0 1680 1070"><rect width="1680" height="1070" fill="#eff4fa"/><g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
def rect(x,y,w,h,fill,r=0):out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
def txt(x,y,s,sz=24,color='#153454',weight='normal',align='start'):
 out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{sz}" fill="{color}" font-weight="{weight}">{s}</text>')
bg='#102943';teal='#13777a';muted='#4e6881'
rect(0,0,1680,8,teal)
txt(60,69,'胸扣银面与刻线的 UV 展开',41,bg,'bold')
txt(1615,63,'基石少女　 V52.7　　　 PMX_UV',24,bg,'bold','end')
txt(60,113,'两图采用相同的 0–1 纹理坐标范围。原版穿带环以金色标出，保留 564 个面的原始坐标与材质。',23,muted)
def chart(ox,data,isnew):
 x=ox+28;y=217;w=694
 rect(ox,143,750,796,'white',14)
 txt(ox+28,191,'Q / R　重新展开' if isnew else 'P2　原有取色方式',28,teal if isnew else bg,'bold')
 txt(ox+719,190,'18 个条带　22 个封口' if isnew else '单点取色',22,muted,'normal','end')
 rect(x,y,w,w,bg,4)
 for i in range(1,10):
  d=i*w/10
  out.append(f'<path d="M{x+d},{y}v{w}M{x},{y+d}h{w}" stroke="#24415e" stroke-width="1"/>')
 z,ff,samples,stats=data
 pts=np.round(z*np.array([w,-w])+[x,y+w],2)
 edges=[set(),set(),set()]
 for k,ii in ff:
  t=0 if k==0 else 1 if k in (1,2,3,8,12) else 2
  for l,r in zip(ii,ii[1:]+ii[:1]):
   p,q=sorted([tuple(pts[l]),tuple(pts[r])])
   if p!=q:edges[t].add((p,q))
 for color,lines in zip(('#fbd797','#79c5e7','#68d3c3'),edges):
  shape=''
  for (a,b),(c,d)in sorted(lines):
   shape+=f'M{a:g} {b:g}'+(f'V{d:g}' if a==c else f'H{c:g}' if b==d else f'L{c:g} {d:g}')
  out.append(f'<path d="{shape}" stroke-width=".86" stroke="{color}" fill="none"/>')
 if not isnew:
  for u,v in np.unique(samples,axis=0):
   X=x+w*u;Y=y+w*(1-v)
   out.append(f'<circle cx="{X:.3f}" cy="{Y:.3f}" r="3.7" stroke="#122c42" stroke-width=".9" fill="#7be7dc"/>')
  txt(x+45,y+223,'非穿带环部分',22,'#a7c7e6')
  txt(x+45,y+284,'7,640 面　/　8 个坐标',38,'#ffffff','bold')
  txt(x+45,y+337,'同一个面的各角点重合，只能取到单点颜色。',23,'#b7d0e7')
  txt(x+45,y+378,'星冠、银环与两翼无法沿曲面连续读取纹理。',23,'#b7d0e7')
  txt(x+45,y+635,'原穿带环　340 个顶点',23,'#fbd797')
  out.append(f'<path d="M{x+319} {y+628}h162l26 18" fill="none" stroke="#fbd797" stroke-width="1.5"/>')
 else:
  txt(x+650,y+626,'带环',17,'#fbd797','normal','middle')
  for xx,yy,txt0 in [(x+21,y+47,'外圈双槽'),(x+21,y+176,'靛蓝衬底'),(x+21,y+273,'带环底座'),(x+21,y+366,'星冠'),(x+356,y+354,'掠翼'),(x+21,y+531,'下耳')]:
   rect(xx-7,yy-24,23*len(txt0)+15,33,'#143950',5);txt(xx,yy,txt0,21,'#f5fbff','bold')
chart(60,old,False);chart(870,new,True)
txt(60,986,'展开检查',25,teal,'bold')
txt(195,986,'新展开部分经三角化得到 15,396 个三角形，UV 零面积数从 15,396 降至 0。新增区域占单位纹理方格的 75.94%。',22,bg)
txt(60,1035,'青蓝线代表连续的金属面片，金线代表穿带环。上图只显示坐标，不包含光照、材质颜色或新增的独立附件。',22,muted)
out.append('</g></svg>')
(D/'Temp/alloy-uv.svg').write_text(''.join(out),'utf8')
print(a,b)

