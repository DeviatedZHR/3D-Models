"""V52.11 fixed-world sections drawn from Blender's evaluated triangles.
python -B -X utf8 Tools/section11.py   |   --test uses only A0, A3 from V52.10, outputs under Temp.
No input pictures. Every plotted contour is from the plane/triangle intersection.
"""
from pathlib import Path
import hashlib,sys,json,math
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parents[1]
TEST='--test' in sys.argv
TRIAL='--trial' in sys.argv
OUT=BASE/'Review/Sections' if not (TEST or TRIAL) else BASE/('Temp/section11_test' if TEST else 'Temp/section11_trial')
INPUT=(BASE.parent/'V52.10/Temp' if TEST else BASE/'Temp')
OUT.mkdir(parents=True,exist_ok=True)
W=1680; H=1140; AA=2
INK='#162f49'; MUT='#50677e'; TEAL='#007874'; EDGE='#d4e0e9'; SKY='#eef4f9'
PAPER='#fbfdff';GHOST='#8599aa'
LAYERS={
    'body':('人体','#c34962',['0972']),
    'under':('贴身层','#987c63',['0973']),
    'dress':('白裙','#008577',['Dress']),
    'coat':('蓝外衣','#2954ab',['0940']),
    'side':('深色叠裙','#7648aa',['Cascade','Middle','Turn']),
    'collar':('翻领及接条','#143073',['0937','0943','0974']),
    'ribbon':('白丝带','#8e4fbb',['0948','0949']),
    'sash':('浅蓝飘带','#078bbf',['0950']),
    'brooch':('金属胸扣','#a85c15',['Metal','Pin']),
    'mount':('支座','#669107',['Seat']),
    'trim':('腰饰','#b97819',['0952','0953'])
}
BASIC=('body','under','dress','coat','side','trim')
TOP=('body','dress','coat','collar','ribbon','sash','brooch','mount')
ALL=tuple(LAYERS)
SPECS={'waist':'腰胯横剖','hem':'腰线与裙摆纵剖','chest':'胸扣与上身衣层','seat':'坐姿腰裙形变','ring':'上半环曲面剖切'}
@lru_cache(None)
def font(size,bold=False):
 return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),round(size*AA))
def xy(p):return tuple(round(x*AA) for x in p)
def text(d,x,y,s,size=22,color=INK,bold=False,anchor='lm'):
 d.text(xy((x,y)),str(s),font=font(size,bold),fill=color,anchor=anchor)
def line(d,x,y,u,v,c,w=1):
 d.line((xy((x,y)),xy((u,v))),fill=c,width=max(1,round(w*AA)))
def rect(d,b,c,edge=None,r=12):
 d.rounded_rectangle(xy(b),r*AA,fill=c,outline=edge,width=AA)
def dash(d,x,y,u,v,c,w,step=16):
 length=math.hypot(u-x,v-y)
 if length<.01:return
 for pos in np.arange(0,length,step):
  a=pos/length;b=min(1,(pos+.54*step)/length)
  line(d,x+(u-x)*a,y+(v-y)*a,x+(u-x)*b,y+(v-y)*b,c,w)
def cut(tri,a,z):
 v=tri[:,:,a];sel=(v.min(1)<=z)&(v.max(1)>z);u=tri[sel]
 if not len(u):return np.empty((0,2,3))
 t=np.roll(u,-1,axis=1);cond=(u[:,:,a]>z)!=(t[:,:,a]>z)
 p=u[cond];q=t[cond];d=q-p
 seg=(p+d*((z-p[:,a])/d[:,a])[:,None]).reshape(-1,2,3)
 return seg[(np.linalg.norm(seg[:,0]-seg[:,1],axis=1)>1.e-7)]
class State:
 def __init__(self,name):
  self.name=name;self.file=INPUT/(name+'.npz')
  z=np.load(self.file);tags=z['ids'][z['part']];faces=z['f'];assert np.all(tags[faces[:,0]]==tags[faces[:,1]])
  self.frames=list(z['frames']);self.n=[self.frames.index(x) for x in (1,160)]
  self.pts=z['v'][self.n].astype('d')*[1,-1,1]
  self.joints={name:p*[1,-1,1] for name,p in zip(z['names'],z['joints'][self.n].transpose(1,0,2))}
  self.faces={k:faces[np.isin(tags[faces[:,0]],ids)]for k,(_,__,ids)in LAYERS.items()}
  assert all(len(v)>0 for v in self.faces.values())
  self.cache={};self.tags=tags
  # Exact global low points of the three specified garment meshes.
  self.lows={}
  for layer,ids in [('dress',['Dress']),('coat',['0940']),('side',['Cascade','Middle','Turn'])]:
   a=self.pts[:,np.isin(tags,ids)]
   self.lows[layer]=a[np.arange(2),a[:,:,2].argmin(1)]
 def sections(self,j,a,z):
  tag=(j,a,z)
  if tag not in self.cache:self.cache[tag]={k:cut(self.pts[j][f],a,z)for k,f in self.faces.items()}
  return self.cache[tag]
 def span(self,z,key):
  p=self.sections(0,2,z)[key]
  return float(np.ptp(p[:,:,0]))
 def probe(self):
  # Ray starting at X = 0 toward +X. First positive hit isolates torso and inner cloth from arms.
  def first(key):
   seg=self.sections(0,2,1070)[key]
   hit=(seg[:,0,1]>20)!=(seg[:,1,1]>20)
   p,q=seg[hit].transpose(1,0,2)
   x=p[:,0]+(q[:,0]-p[:,0])*(20-p[:,1])/(q[:,1]-p[:,1])
   return float(x[x>0].min())
  body=first('body');dress=first('dress')
  return dict(body=body,dress=dress,clearance=dress-body)
 def rail(self):
  p=self.sections(0,2,1341)['brooch']
  hit=(p[:,0,0]>16)!=(p[:,1,0]>16)
  u,v=p[hit].transpose(1,0,2)
  d=u[:,1]+(v[:,1]-u[:,1])*(16-u[:,0])/(v[:,0]-u[:,0])
  return dict(width1341=self.span(1341,'brooch'),width1345=self.span(1345,'brooch'),rear=float(d.min()),front=float(d.max()))
 def results(self):
  zz=[950,1040,1070,1090,1110,1130]
  return dict(waist_probe=self.probe(),rail=self.rail(),sha=hashlib.sha256(self.file.read_bytes()).hexdigest(),hipL=self.joints['hipL'].round(4).tolist(),
     low_points={k:a.round(4).tolist()for k,a in self.lows.items()},
     cross_widths={z:{k:round(self.span(z,k),4) for k in ('dress','coat')}for z in zz},
     cut_counts={'%d-%s-%g'%([1,160][j],'XDZ'[a],z):{k:len(v)for k,v in q.items()}for (j,a,z),q in self.cache.items()})
def ticks(l,h,t):
 return np.arange(np.ceil((l-.0001)/t)*t,h+.0001,t)+0.
class Plate:
 def __init__(self,state,orig,name,metrics,layers):
  self.state=state; self.base=orig;self.j=int(name=='seat');self.group=name; self.layers=layers
  self.pic=Image.new('RGB',(W*AA,H*AA),SKY);d=self.d=ImageDraw.Draw(self.pic)
  d.rectangle(xy((0,0,W,100)),fill=INK)
  rect(d,(28,19,127,81),'#bcf4e7',r=10);text(d,77,48,state.name,36,INK,True,'mm')
  text(d,153,46,SPECS[name],35,'#ffffff',True)
  text(d,W-30,48,'V52.11     /     '+('F160   坐姿' if self.j else 'F001   自然垂臂')+'     /     单位  mm',23,'#e3effc',True,'rm')
  x=32
  for layer in layers:
   tag,c,_=LAYERS[layer];line(d,x,135,x+32,135,c,5)
   text(d,x+41,134,tag,21,c,True);x+=78+21*len(tag)
  if state!=orig:
   dash(d,W-220,135,W-165,135,GHOST,2.5);text(d,W-154,134,orig.name+' 同帧',20,MUT,True)
  n=len(metrics);bw=(W-48)/n
  for i,(label,val) in enumerate(metrics):
   x=24+bw*i
   rect(d,(x+6,1012,x+bw-6,1080),'#dceaf3',r=10)
   text(d,x+23,1044,label,22,MUT,True)
   text(d,x+bw-24,1044,val,27,INK,True,'rm')
 def panel(self,b,title,axis,z,bounds,grid,marker=False,detail=None):
  # World axes X, D=-Y, Z. Plots are isotropic, even where cropping changes magnification.
  a='XDZ'.index(axis);ij=((1,2),(0,2),(0,1))[a];x0,y0,x1,y1=b
  d=self.d;rect(d,b,'#ffffff',EDGE)
  text(d,x0+20,y0+31,title,24,INK,True)
  text(d,x1-20,y0+31,f'{axis} = {z:g}',22,TEAL,True,'rm')
  left=x0+76;right=x1-23;top=y0+71;bottom=y1-48
  l,r,bot,hi=bounds;sc=min((right-left)/(r-l),(bottom-top)/(hi-bot))
  u0=(right+left-sc*(r-l))*.5;u1=u0+sc*(r-l)
  v0=(top+bottom-sc*(hi-bot))*.5;v1=v0+sc*(hi-bot)
  u0=round(u0);v0=round(v0);u1=round(u1);v1=round(v1)
  canvas=Image.new('RGB',xy((u1-u0,v1-v0)),PAPER)
  cd=ImageDraw.Draw(canvas)
  for t in ticks(l,r,grid):
   u=(t-l)*sc
   if u1-u0-u<39:continue
   line(cd,u,0,u,v1-v0,EDGE if t else '#b0c9d9',1 if t else 1.5)
   text(d,u0+u,v1+21,f'{t:g}',17,MUT,False,'mm')
  for t in ticks(bot,hi,grid):
   v=(hi-t)*sc
   if v<22:continue
   line(cd,0,v,u1-u0,v,EDGE if t else '#b0c9d9',1 if t else 1.5)
   text(d,u0-10,v0+v,f'{t:g}',17,MUT,False,'rm')
  text(d,u1,v1+21,'XDZ'[ij[0]],17,INK,True,'rm')
  text(d,u0-10,v0+1,'XDZ'[ij[1]],17,INK,True,'rm')
  for st in ([self.base,self.state] if self.state!=self.base else [self.state]):
   ghost=st!=self.state
   for key,seg in st.sections(self.j,a,z).items():
    if key not in self.layers:continue
    s=seg[:,:,ij]
    s=s[((s[:,:,0].max(1)>=l)&(s[:,:,0].min(1)<=r)&(s[:,:,1].max(1)>=bot)&(s[:,:,1].min(1)<=hi))]
    points=(s-[l,hi])*[sc,-sc]
    co=LAYERS[key][1];w=3.4 if key in ('body','dress','coat')else 2.7
    if ghost:
     if key not in self.layers:continue
     for (x,y),(u,v) in points:
      # Stable diagonal screen-space dash phase, independent of edge density.
      length=math.hypot(x-u,y-v)
      if length<.01:continue
      if abs(x-u)>abs(y-v):a0,a1=x,u
      else:a0,a1=y,v
      if a1<a0:a0,a1=a1,a0;x,y,u,v=u,v,x,y
      for t in range(math.floor(a0/13),math.ceil(a1/13)+1):
       start=max(a0,t*13);end=min(a1,t*13+7)
       if start>=end:continue
       i=(start-a0)/(a1-a0);j=(end-a0)/(a1-a0)
       line(cd,x+(u-x)*i,y+(v-y)*i,x+(u-x)*j,y+(v-y)*j,GHOST,1.8)
    else:
     pts=np.rint(points*AA).astype(int).tolist()
     for (x,y),(u,v) in pts:
      cd.line((x,y,u,v),fill=co,width=round(w*AA))
      for px,py in [(x,y),(u,v)]:
       h=round(w*AA/2)-1;cd.ellipse((px-h,py-h,px+h,py+h),fill=co)
  if self.group=='waist' and title.startswith('04'):
   info=self.state.probe()
   x=(info['body']-l)*sc;u=(info['dress']-l)*sc;y=(hi-20)*sc
   co='#bb304c' if u<x else '#142c49'
   line(cd,x,y,u,y,co,2.2)
   for z,k in [(x,'body'),(u,'dress')]:
    cd.ellipse(xy((z-4.5,y-4.5,z+4.5,y+4.5)),fill=LAYERS[k][1],outline='white',width=AA)
  if self.group=='ring' and (title.startswith('01') or title.startswith('04')):
   probe=self.state.rail()
   if a==2:
    p1=((16-l)*sc,(hi-probe['rear'])*sc);p2=((16-l)*sc,(hi-probe['front'])*sc)
   else:
    p1=((probe['rear']-l)*sc,(hi-1341)*sc);p2=((probe['front']-l)*sc,(hi-1341)*sc)
   line(cd,*p1,*p2,INK,1.7)
   for x,y in [p1,p2]:
    cd.ellipse(xy((x-4.5,y-4.5,x+4.5,y+4.5)),fill=INK,outline='white',width=AA)
  if marker:
   for k in marker:
    p=self.state.joints[k][self.j];x,y=(p[list(ij)]-[l,hi])*[sc,-sc]
    if 12<x<u1-u0-12 and 12<y<v1-v0-12:
     cd.ellipse(xy((x-7,y-7,x+7,y+7)),fill='white',outline=INK,width=2*AA)
     cd.ellipse(xy((x-3,y-3,x+3,y+3)),fill=INK)
  if detail:
   left,right,low,high=detail
   xx,yy=(left-l)*sc,(hi-high)*sc;du,dv=sc*(right-left),sc*(high-low)
   for i,j,k,h in [(xx,yy,xx+du,yy),(xx,yy,xx,yy+dv),(xx,yy+dv,xx+du,yy+dv),(xx+du,yy,xx+du,yy+dv)]:dash(cd,i,j,k,h,INK,1.5,8)
  self.pic.paste(canvas,xy((u0,v0)))
  d.rectangle(xy((u0,v0,u1,v1)),outline='#cbd9e6',width=AA)
 def export(self,s):
  text(self.d,30,1106,s,20,MUT)
  text(self.d,W-30,1106,'D 向前    ·    X 向角色左侧    ·    Z 向上',20,TEAL,True,'rm')
  self.pic.resize((W,H),Image.Resampling.LANCZOS).save(OUT/f'{self.state.name}-{self.group}.webp',lossless=True,method=2)


LAYERS['sleeve']=('袖身袖口','#476dae',['0935','0936','0938','0939','0941','0942'])
def make(st,ref,old):
 def hi(key,i):return f'{st.lows[key][i,2]:.1f}'
 def fmt(val):return f'{val:.1f}'
 p=Plate(st,ref,'waist',[('Z 1090 白裙宽',fmt(st.span(1090,'dress'))),('Z 1090 外衣宽',fmt(st.span(1090,'coat'))),('Z 1070 白裙宽',fmt(st.span(1070,'dress'))),('图 04   左侧余量',f"{st.probe()['clearance']:+.2f}")],BASIC+('sleeve',))
 p.panel((26,168,830,570),'01   腰段','Z',1090,(-370,370,-145,145),100)
 p.panel((850,168,1654,570),'02   髋段','Z',950,(-406,406,-190,190),100)
 box=(55,195,-10,54)
 p.panel((26,587,830,992),'03   腰胯过渡','Z',1070,(-380,380,-155,155),100,detail=box)
 p.panel((850,587,1654,992),'04   腰侧局部放大','Z',1070,box,20)
 p.export('图 04 放大图 03 框内。Z 1070、D 20 处沿 +X 量取白裙与人体首个交点之差，负值表示人体超出该层。')
 p=Plate(st,ref,'hem',[('左髋关节高',fmt(st.joints['hipL'][0,2])),('白裙最低点',hi('dress',0)),('外衣最低点',hi('coat',0)),('叠裙最低点',hi('side',0))],BASIC+('sleeve',))
 p.panel((26,168,530,992),'01   正中纵剖','X',0,(-200,200,710,1420),100)
 p.panel((548,168,1052,992),'02   左髋纵剖','X',76,(-200,200,710,1420),100,marker=['hipL'])
 p.panel((1070,168,1654,992),'03   冠状剖面','D',0,(-280,280,710,1420),100,marker=['hipL','hipR'])
 p.export('圆点为髋关节在剖面上的投影。最低点取各层全网格最低顶点，位置可以偏离所示切面。')
 def maxd(a):
  return fmt(st.pts[0,np.isin(st.tags,LAYERS[a][2]),1].max())
 p=Plate(st,ref,'chest',[('胸扣最前 D',maxd('brooch')),('支座最前 D',maxd('mount')),('白丝带最前 D',maxd('ribbon')),('飘带最前 D',maxd('sash'))],TOP)
 box=(38,174,1298,1368)
 p.panel((26,168,774,992),'01   胸前纵剖','X',0,(-200,194,1090,1430),50,detail=box)
 p.panel((792,168,1654,570),'02   星冠与支座放大','X',0,box,10)
 p.panel((792,587,1654,992),'03   支座横剖','Z',1323,(-74,74,89,155),10)
 p.export('图 01 上方虚线框对应图 02。最前 D 取各零件全网格前向极值，不能用差值推断接触间隙。')
 p=Plate(st,ref,'seat',[('左髋关节高',fmt(st.joints['hipL'][1,2])),('白裙最低点',hi('dress',1)),('外衣最低点',hi('coat',1)),('叠裙最低点',hi('side',1))],BASIC+('sleeve',))
 box=(-190,110,585,745)
 p.panel((26,168,774,992),'01   左髋与膝纵剖','X',76,(-340,380,270,960),100,marker=['hipL','kneeL'],detail=box)
 p.panel((792,168,1654,570),'02   大腿与裙片放大','X',76,box,40)
 p.panel((792,587,1654,992),'03   髋部横剖','Z',620,(-345,345,-317,138),100)
 p.export('圆点为髋膝关节投影。图 02 放大图 01 的框选处。坐姿为骨骼驱动检查，未解算座面接触。')
 v=st.rail()
 p=Plate(st,old if st.name.startswith('B')else ref,'ring',
    [('Z 1341 金属宽',fmt(v['width1341'])),('Z 1345 金属宽',fmt(v['width1345'])),('取样处后缘 D',fmt(v['rear'])),('取样处前缘 D',fmt(v['front']))],('body','dress','collar','brooch','mount'))
 p.panel((26,168,830,570),'01   上环横剖','Z',1341,(-41,41,87,127),10)
 p.panel((850,168,1654,570),'02   近星冠横剖','Z',1345,(-41,41,83,123),10)
 p.panel((26,587,830,992),'03   角色右侧纵剖','X',-16,(64,143,1317,1358),10)
 p.panel((850,587,1654,992),'04   角色左侧纵剖','X',16,(64,143,1317,1358),10)
 p.export('金属宽取同高截线的 X 极差。图 01、04 中的黑点标出 X 16、Z 1341 处穿过金属件的最前与最后交点。')
if __name__=='__main__':
 keys=['A0','A3']if TEST else ['A0','A3','B1','B2','B3']
 ref=State('A0');old=State('A3')
 result={'method':'world mm, X anatomical left, D = -Y anterior, Z up; planes cut each triangle using (min <= plane < max), ghost is A0 at same frame, except B1-B3 ring uses A3; waist_probe ray toward +X at D20 Z1070. Rail depth at X16 Z1341, no interpolation between disconnected contours. Low points on all vertices of corresponding layer. Joint and low point arrays in F001 then F160 order.','panels':SPECS,'layers':LAYERS,'models':{}}
 for key in keys:
  st=ref if key=='A0' else old if key=='A3' else State(key)
  make(st,ref,old);result['models'][key]=st.results()
  print('drawn',key,flush=True)
 path=OUT/'sections.json' if TEST or TRIAL else BASE/'Audit/sections.json'
 path.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
