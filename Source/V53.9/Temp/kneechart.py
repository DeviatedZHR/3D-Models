import numpy as np,sys
from pathlib import Path
sys.path.insert(0,'V53.5/Tools')
import kit535 as k
x=dict(np.load('V52.9/Temp/ref/X.npz'))
r=dict(np.load('V53.3/Temp/refsX.npz'))
z=dict(np.load('V53.3/ProbeX/raw.npz'))
v=np.load('V53.8/Temp/W1.npy',mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]
j=dict(np.load('V53.8/Temp/W1_bones.npz'))
w=v[0];part=(w[:,0]>0)&(w[:,2]>460)&(w[:,2]<712);idx=np.flatnonzero(part);S=k.d['src'][idx];
from scipy.spatial import cKDTree as Tree
mask=np.flatnonzero((x['part']==9)&(x['p'][:,2]>367)&(x['p'][:,2]<820))
dist,B=Tree(x['p'][mask]).query(k.q[idx]);B=mask[B]
m=[list(x['n']).index('左'+b)for b in ('足D','ひざD','足首D')]
weight=np.array([np.where(x['ids'][B]==key,x['ws'][B],0).sum(1)for key in m]).T
h,t=weight[:,0],weight[:,1]
def rot(A,B):
 c=A[1]*B[2]-A[2]*B[1];u=A[1]*B[1]+A[2]*B[2];c,u=np.array([c,u])/np.hypot(c,u);return np.array([[1,0,0],[0,u,-c],[0,c,u]])
def lbs(base,js):
 b=x['loc'][m]
 p=(base-b[1])@rot(b[0]-b[1],js[0]-js[1]).T
 q=(base-b[1])@rot(b[2]-b[1],js[2]-js[1]).T
 return js[1]+h[:,None]*p+t[:,None]*q

st=np.load('V53.9/Temp/kneesweep.npz')
old=np.load('V53.9/Temp/kneeold.npz')
raw=np.load('V53.9/Temp/kneeraw.npz')
def ray(p,t,c,d):
 d=d/np.linalg.norm(d)
 a=p[t];a=a[(a[:,:,0].min(1)<c[0])&(a[:,:,0].max(1)>c[0])]
 normal=np.cross(d,[1,0,0])
 x,y,z=(a-c).transpose(2,0,1)
 u=(a-c)@normal
 l=(a-c)@d
 mat=np.stack([x,u,l*0+1],axis=1)
 good=abs(np.linalg.det(mat))>.000001
 beta=np.linalg.inv(mat[good])[:,:,2]
 val=(beta*l[good]).sum(1)
 return np.unique(np.round(val[(val>0)&(beta.min(1)>=-.000001)],2)).tolist()
def metrics(p,t,g):
 hip,center,ankle=g
 a,b=hip-center,ankle-center
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
 n=b-a@b*a;n=n/np.linalg.norm(n)
 m=a-a@b*b;m=m/np.linalg.norm(m)
 return [ray(p,t,center,a+b)] + [ray(p,t,center+a*j,n) for j in [65.,90.,120.]]+[ray(p,t,center+b*j,m) for j in [53.,66.,85.]]

import json
report=json.loads(Path('V53.9/Audit/knee539.json').read_text())
ink='#132d49';gray='#54697e';pale='#f1f5f9';aqua='#00786c';amber='#ae580f';purple='#654a9d'
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1650" height="1150" viewBox="0 0 1650 1150"><title>基石少女 V53.9 · 左膝屈曲剖面实测</title><style>text{font-family:"Microsoft YaHei UI","Noto Sans CJK SC",sans-serif}</style>']
def box(x,y,w,h,c,r=0,d=''):
 out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {d}/>')
def text(x,y,s,size=18,c=ink,wt=400,anchor='start'):
 out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{wt}" text-anchor="{anchor}">{s}</text>')
def line(p,q,c,width=1,d=''):
 out.append(f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" stroke="{c}" stroke-width="{width}" {d}/>')
def dot(p,rad,c):
 out.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{rad}" fill="{c}"/>')
box(0,0,1650,1150,pale)
text(42,42,'基石少女     /     V53.9     /     变形复核',19,aqua,650)
text(42,100,'左膝矢状剖面',39,ink,700)
for ji,(col,txt0) in enumerate([(amber,'W1  原版'),(aqua,'W2  调整后'),(purple,'X  小刻参考')]):
 i=895+ji*240
 line((i,83),(i+48,83),col,4 if ji!=1 else 6)
 text(i+60,90,txt0,21,col,650)
for block,f in enumerate([150,160]):
 x0=40+800*block
 box(x0,130,770,870,'white',20,'stroke="#cadae6"')
 text(x0+25,176,['F150   屈膝','F160   坐姿'][block],25,ink,700)
 text(x0+741,176,['同角度，分离蒙皮影响','坐姿与蒙皮共同调整'][block],19,gray,400,'end')
 ox=x0+220;oy=479;sc=2.15
 def plot(y,z):return (ox+sc*y,oy-sc*z)
 out.append(f'<defs><clipPath id="grid{block}"><rect x="{x0+23}" y="211" width="724" height="552"/></clipPath></defs><g clip-path="url(#grid{block})">')
 box(x0+23,211,724,552,'#f9fbfe')
 for p in range(-200,300,25):
  line(plot(-110,p),plot(260,p),'#cad9e5'if p==0 else'#e6edf5')
  line(plot(p,-160),plot(p,160),'#cad9e5'if p==0 else'#e6edf5')
 ix=list(r['frames']).index(f)
 js=r['joints'][ix,19:22]
 p0=j['src_heads'][f,m]
 face=r['f'][r['part'][r['f'][:,0]]==9]
 for color,trial,faces,pivot in [(amber,v[f],k.T,p0),(purple,r['v'][ix],face,js),(aqua,st['v'][f],k.T,js)]:
  pp=trial-pivot[1]
  seg=pp[faces]
  seg=seg[(seg[:,:,0].min(1)<=0)&(seg[:,:,0].max(1)>0)]
  start=seg.reshape(-1,3);end=seg[:,[1,2,0]].reshape(-1,3)
  ids=(start[:,0]>0)!=(end[:,0]>0)
  start=start[ids];end=end[ids]
  vals=(start+(end-start)*(-start[:,:1]/(end[:,:1]-start[:,:1]))).reshape(-1,2,3)
  paths=''.join('M%.2f %.2f L%.2f %.2f'%(*plot(*p[1:]),*plot(*q[1:]))for p,q in vals)
  out.append(f'<path d="{paths}" stroke="{color}" stroke-linecap="round" fill="none" stroke-width="{4.8 if color==aqua else 3.3}"/>')
  if color!=purple:
   for sign in [0,2]:
    vec=(pivot[sign]-pivot[1]);vec=vec/np.linalg.norm(vec)
    line(plot(0,0),plot(*(vec*250)[1:]),color,1.75,'stroke-dasharray="7 5" opacity=".65"')
 hip,orig,ankle=js
 upper=(hip-orig)/np.linalg.norm(hip-orig)
 lower=(ankle-orig)/np.linalg.norm(ankle-orig)
 for name,dr,second,dist,slot in [('A',upper,lower,90,2),('B',lower,upper,66,5)]:
  normal=second-upper.dot(lower)*dr;normal=normal/np.linalg.norm(normal)
  begin=dist*dr
  end=begin+normal*report['frames'][str(f)]['corrected']['probes'][slot]
  left,right=plot(*begin[1:]),plot(*end[1:])
  line(left,right,ink,2.8);dot(left,4.4,ink);dot(right,4.4,ink)
  ctr=plot(*(begin-(13 if name=="A" else 7)*normal+5*dr)[1:]);dot(ctr,14,ink);text(ctr[0],ctr[1]+6,name,17,'white',650,'middle')
 dot((ox,oy),7,'white');dot((ox,oy),4,ink)
 text(ox-12,oy-11,'膝心',16,ink,500,'end')
 out.append('</g>')
 line((x0+44,235),(x0+44+25*sc,235),gray,2)
 for k0 in (x0+44,x0+44+25*sc):line((k0,230),(k0,240),gray,2)
 text(x0+108,241,'25 mm',16,gray)
 text(x0+45,740,'← 前',16,gray);text(x0+722,740,'后 →',16,gray,400,'end')
 for t0,(title,sp,clr) in enumerate([('测点至皮肤距离  /  mm',26,gray),('W1',431,amber),('W2',565,aqua),('小刻',701,purple)]):
  text(x0+sp,811,title,20,clr,600,'middle' if t0 else 'start')
 for k0,(label,pos) in enumerate([('A   沿股骨向髋 90 mm 处',2),('B   沿胫骨向踝 66 mm 处',5)]):
  yc=865+53*k0
  line((x0+24,yc-35),(x0+745,yc-35),'#e3eaf0')
  text(x0+26,yc,label,20,ink,500)
  for i0,(name,clr,sp)in enumerate([('W1',amber,431),('corrected',aqua,565),('X',purple,701)]):
   text(x0+sp,yc,'%.1f'%report['frames'][str(f)][name]['probes'][pos],22,clr,650,'middle')
 text(x0+25,970,['同角度下，膝后位置仍会随蒙皮分配改变。','参考膝窝内有折回。调整后保留必要的接触余量。'][block],18,gray)
text(42,1044,'曲线沿左膝中心切取，仅平移对齐膝心，保留各自骨段方向和等比例尺寸。细虚线标示骨轴，图中 A、B 标线取自 W2。',19,ink)
text(42,1083,'沿膝心向髋或踝移动指定距离，在屈膝平面中垂直朝另一骨段测到皮肤，取第一个交点。表格按各版本的骨轴分别计算。',19,gray)
text(42,1122,'以工程动作与 PMX 参考采样对照。小刻左膝原始皮肤在 F150、F160 分别检出 28、52 对相交三角面，完整照搬会保留这些折叠。',19,gray)
out.append('</svg>')
Path('V53.9/Audit/knee539.svg').write_text(''.join(out),'utf8')
