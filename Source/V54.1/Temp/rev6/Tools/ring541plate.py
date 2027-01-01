from ring541math import *
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import ConvexHull
tag=sys.argv[-1]if len(sys.argv)>1 else 'opt2'
trial=np.load(T/f'ring541{tag}.npz');data=json.loads((T/f'ring541{tag}.json').read_text());meta=trial['sha'].item()[:8]
h=2;img=Image.new('RGB',(h*1520,h*1065),'#F2F5F8');d=ImageDraw.Draw(img)
def txt(x,y,t,sz=23,b=False,c='#253D53',an='la'):
 d.text((x*h,y*h),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz*h),fill=c,anchor=an)
def line(x,y,a,b,c='#C6D2DA',l=2):
 d.line((x*h,y*h,a*h,b*h),fill=c,width=l*h)
def points(P):return [tuple(v)for v in P*h]
def circum(pts):
 c=pts.mean(0);return pts[np.argsort(np.arctan2((pts-c)[:,1],(pts-c)[:,0]))]
def cut(t,center,n,E):
 s=t;segments=[]
 for tri in s:
  q=tri-center;h=q@n;v=np.roll(q,1,0);e=np.roll(h,1)
  good=(e*h<0)
  if good.sum()!=2:continue
  qq=q[good]+(v[good]-q[good])*(h[good]/(h[good]-e[good]))[:,None]
  segments.append(qq@E)
 return np.array(segments)
txt(39,21,'V54.1   /   指环与右手中指的佩戴位置',40,True)
txt(1482,32,'F171    近节横剖面',29,True,'#166462','ra')
txt(39,86,'同一比例显示两版的指环中面。每张图都以该处的中指截面中心为原点，肤色显示手指，蓝线显示珐琅环身。',23)
for j,key in enumerate(['before','after']):
 x=39+j*730;cx=x+345;cy=412;scale=20.
 st=data[key+'_stats'];a=np.array(st['f171']);c=a[:3];n=a[3:6];P=r if j==0 else trial['p'][171];n=unit(np.linalg.svd(P[112:368]-P[112:368].mean(0),full_matrices=False)[2][-1]);n*=np.sign(n[2]);c=P.mean(0)
 X=unit(np.cross([0,1.,0.],n));Y=np.cross(n,X);E=np.stack([X,Y],1)
 center=a[6:8]
 def proj(P):return (P-center)*[scale,-scale]+[cx,cy]
 sec=section(p,c,n);v=proj((sec-c)@E)
 d.rounded_rectangle((x*h,151*h,(x+700)*h,733*h),radius=15*h,fill='white',outline='#E1E6EB')
 txt(x+24,170,'原版  /  戒圈偏离中指' if not j else '调整后  /  指环沿指节居中',26,True)
 pts=circum(v);d.polygon(points(pts),fill='#F5D5BE',outline='#B7775C',width=2*h)
 for step in [-5,0,5]:
  line(cx-290,cy+step*scale,cx+290,cy+step*scale,'#DDDFDF',1)
  line(cx+step*scale,cy-165,cx+step*scale,cy+165,'#DDDFDF',1)
 for seg in cut(P[rf[np.all(rf<112,axis=1)]],c,n,E):
  d.line(points(proj(seg)),fill='#184888',width=h*5)
 loc=proj(np.zeros(2));line(cx,cy,*loc,'#AA3130',2)
 line(cx-9,cy,cx+9,cy,'#B33128',3);line(cx,cy-9,cx,cy+9,'#B33128',3)
 e,g=loc;d.ellipse(((e-6)*h,(g-6)*h,(e+6)*h,(g+6)*h),outline='#183E72',width=2*h)
 line(x+28,547,x+128,547,'#213C50');line(x+28,541,x+28,553,'#213C50');line(x+128,541,x+128,553,'#213C50');txt(x+45,507,'5 mm',19)
 txt(x+24,606,'中心偏移',21);txt(x+24,642,'%.3f mm'%np.linalg.norm(center)if np.linalg.norm(center)>=.001 else '<0.001 mm',26,True,'#156761')
 txt(x+255,606,'轴向偏角',21);txt(x+255,642,'%.3f°'%a[10],26,True,'#156761')
 txt(x+459,606,'戒圈轴向宽度',21);txt(x+459,642,'%.3f mm'%a[13],26,True,'#156761')
 txt(x+24,689,'指环与手指相交   %d / 172'%st['bvh_frames'],22,True,'#A44F38'if not j else '#136C61')
txt(39,770,'172 帧连续动作复核',30,True)
if 'geometric_clearance_mm'in data['after_stats']:txt(1482,772,'最近间隙约 %.3f mm   /   计入边与边最近点'%data['after_stats']['geometric_clearance_mm'][0],24,True,'#136C61','ra')
txt(39,830,'调整后，指环中心相对中指截面的最大偏移约 %.3f mm，戒圈轴线与指节局部方向的最大夹角约 %.3f°。'%(data['after_stats']['center_offset_mm'][-1],data['after_stats']['axis_error_deg'][-1]),24)
txt(39,882,'戒圈三部分同步向指尖下移 4.94 mm，横截面等比放大 3.1%，保留原有宽度、颜色及骨骼绑定。',24)
txt(39,937,'以截面多边形的面积重心定位，局部轴向取中心前后各 3 mm 的截面重心连线。图中只画穿过中央平面的环身。',21,False,'#476177')
txt(39,986,('正式工程回读  'if tag=='formal' else '工程副本试验  ')+meta+'    /    0972 手部     0845 珐琅     0846、0847 银色装饰边',20,False,'#476177')
img.resize((1520,1065),Image.Resampling.LANCZOS).save(T/f'ring541{tag}.png')
