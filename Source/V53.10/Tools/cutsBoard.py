"""Compact, fixed-scale overview of selected sections. Source is the same 0.01 mm packed cross-section archive used by the viewer."""
import base64,math
from pathlib import Path
layers={
'skin':('人体','#b05034'),'limb':('人体','#b05034'),'dress':('内搭','#008474'),'coat':('外衣','#1a4dc4'),'lapel':('翻领','#8744c6'),'arm':('袖片','#2084b0'),'seam':('连接片','#b53075'),'buckle':('胸扣','#ad7504'),'mount':('固定件','#68472e'),'bow':('丝带','#1d91a6'),'skirt':('叠裙','#574575'),'short':('安全裤','#536f83'),'stock':('袜鞋','#344e7a'),'trim':('配饰','#cd8210'),'head':('头发与头部','#687889'),'plume':('光羽','#8f90be')}
def restore(s):
 it=iter(base64.b64decode(s));x=y=0;lst=[]
 def number():
  value=shift=0
  while True:
   a=next(it);value|=(a&127)<<shift;shift+=7
   if a<128:return value
 def d():
  n=number()
  return (n>>1)^-(n&1)
 while True:
  try:n=number()
  except StopIteration:break
  path=[]
  for _ in range(n):
   x+=d();y+=d();path.append((x/100.,y/100.))
  lst.append(path)
 return lst
def draw(data,folder):
 pairs=list(data['versions'])
 cache={}
 def get(n):
  if n not in cache:cache[n]=restore(data['pool'][n])
  return cache[n]
 for idx,(f,xx,zz,topic,detail) in enumerate([
  (171,60,1255,'站立 · 胸前衣层','胸前主弧'),
  (37,0,1323,'上举 · 胸扣与领口','胸扣与底托'),
  (150,76,493,'半蹲 · 膝窝形态','膝后过渡'),
  (160,76,493,'坐姿 · 小腿轮廓','屈膝与袜筒')
 ],1):
  idf=str(f);kh,kz=data['knee'][idf];dh,dz=data['offset'][idf]
  x='x'+str(xx);z='z'+str(zz);level=data['heights'][idf][str(zz)]
  rows={v:data['sections'][v][idf] for v in pairs}
  used=set(n for key in (x,z) for n in rows[pairs[-1]][key])
  c=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000" font-family="Microsoft YaHei UI,Microsoft YaHei,PingFang SC,sans-serif"><rect width="1600" height="1000" fill="#f0f4f8"/>']
  def txt(x,y,t,size=18,col='#112c48',wt=500,anchor='start'):
   c.append(f'<text x="{x:.1f}" y="{y:.1f}" font-weight="{wt}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{t}</text>')
  def line(x1,y1,x2,y2,color='#dfe8f1',weight=1,dash=''):
   c.append(f'<path d="M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}" stroke="{color}" stroke-width="{weight}" fill="none" stroke-dasharray="{dash or "none"}"/>')
  def panel(a,b,w,h,title,definition):
   c.append(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="white" rx="15" stroke="#cad9e7"/>')
   txt(a+20,b+35,title,21,'#173651',700)
   txt(a+w-20,b+35,definition,17,'#45647b',500,'end')
   line(a,b+53,a+w,b+53)
  txt(30,35,'基石少女      /      V53.10      /      纵横剖面     '+str(idx).zfill(2),17,'#006e68',700)
  txt(30,84,'F'+str(f).zfill(3)+'    '+topic,34,'#12304c',700)
  if len(pairs)>1:
   line(930,63,982,63,'#9e6d42',3,'7 5')
   txt(997,70,'W2 对照轮廓',20,'#7d542f',600)
   line(1177,63,1229,63,'#008474',3)
   txt(1244,70,'X1 分层轮廓',20,'#006c65',600)
  else:txt(990,70,'W2   /   预检',21,'#006c65',600)
  txt(1570,70,'单位  mm',18,'#45647b',500,'end')
  def graph(a,b,w,h,key,name,box=None):
   vertical=key[0]=='x'
   pts=[p for v in pairs for j in rows[v][key].values() for path in get(j) for p in path]
   if not box:
    xys=list(zip(*pts));x0,x1=min(xys[0]),max(xys[0]);y0,y1=min(xys[1]),max(xys[1])
    box=(.5*(x0+x1),.5*(y0+y1),(x1-x0)*1.08,(y1-y0)*1.10)
   cx,cy,ww,hh=box
   s=min((w-20)/ww,(h-18)/hh)
   X=lambda u:a+w/2+(u-cx)*s
   Y=lambda v:b+h/2+(v-cy)*s*(-1 if vertical else 1)
   # All paths share one isotropic scale in a panel.
   c.append(f'<defs><clipPath id="{name}"><rect x="{a}" y="{b}" width="{w}" height="{h}" rx="5"/></clipPath></defs><g clip-path="url(#{name})">')
   unit=next(n for n in [5,10,20,25,50,100,200,250,500] if n*s>=36)
   for i in range(math.ceil((cx-w/2/s)/unit),1+math.floor((cx+w/2/s)/unit)):
    line(X(i*unit),b,X(i*unit),b+h,'#d2dde9' if not i else '#edf2f6')
   for i in range(math.ceil((cy-h/2/s)/unit),1+math.floor((cy+h/2/s)/unit)):
    line(a,Y(i*unit),a+w,Y(i*unit),'#d2dde9' if not i else '#edf2f6')
   if vertical:line(a,Y(level),a+w,Y(level),'#77a4bb',1.6,'7 5')
   else:line(X(xx),b,X(xx),b+h,'#77a4bb',1.6,'7 5')
   for v in pairs:
    ctrl=v!=pairs[-1]
    for n,k in rows[v][key].items():
     if ctrl and k==rows[pairs[-1]][key].get(n):continue
     color='#9e6d42' if ctrl else layers[n][1]
     attrs='stroke-dasharray="6 4" opacity=".95" stroke-width="2.3"' if ctrl else ('stroke-width="1.6"' if name=='prof' else 'stroke-width="2.4"')
     paths=[]
     for path in get(k):
      if max(X(p[0]) for p in path)<a or min(X(p[0])for p in path)>a+w or max(Y(p[1])for p in path)<b or min(Y(p[1])for p in path)>b+h:continue
      paths.append('M'+' '.join(f'{X(u):.2f},{Y(y):.2f}'for u,y in path))
     if paths:c.append(f'<path d="{"".join(paths)}" stroke="{color}" fill="none" {attrs} stroke-linecap="round" stroke-linejoin="round"/>')
   c.append('</g>')
   step=next(n for n in [5,10,20,25,50,100,150,200,250,500] if n*s>=62)
   xlab=a+9;ylab=b+h+19
   line(xlab,ylab,xlab+step*s,ylab,'#527388',1.8)
   for x1 in [xlab,xlab+step*s]:line(x1,ylab-4,x1,ylab+4,'#527388',1.8)
   txt(xlab+step*s+9,ylab+6,str(step)+' mm',15,'#46667c')
   txt(a+w-5,ylab+6,'前方 →' if vertical else '前方 ↓',16,'#45647b',500,'end')
  panel(28,114,438,750,'A   完整纵剖',f'X = {xx} mm')
  graph(44,182,406,638,x,'prof')
  panel(484,114,1088,366,'B   完整横剖',f'Z = {level} mm')
  graph(500,180,1056,258,z,'axial')
  panel(484,497,1088,367,'C   纵剖放大 · '+detail,f'X = {xx} mm')
  box=[(dh+128,1255+dz,120,145),(dh+134,1323+dz,110,118),(kh-55,kz-32,308,238),(kh-58,kz-24,295,238)][idx-1]
  graph(500,562,1056,258,x,'local',box)
  legend=[n for n in layers if n in used and n!='limb']
  gap=min(146,1534/max(1,len(legend)))
  for i,n in enumerate(legend):
   lab,col=layers[n];a=30+gap*i;line(a,906,a+24,906,col,3);txt(a+32,912,lab,16,'#2c4b63',500)
  txt(30,966,'浅蓝虚线标出相邻剖面的位置。每幅图的横纵比例相同，图间缩放不同。轮廓取自实际变形三角面，未闭合处保留原始开口。',17,'#48667c')
  c.append('</svg>')
  (folder/f'cuts{idx:02}.svg').write_text(''.join(c),'utf8')
if __name__=='__main__':
 import json
 src=Path(__file__).resolve().parents[1]/'Temp'
 draw(json.loads((src/'cuts5310.json').read_text('utf8')),src)
