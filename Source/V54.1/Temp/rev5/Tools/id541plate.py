from id541 import *
from PIL import Image,ImageDraw,ImageFont
import json
doc=json.loads((T/'id541findings.json').read_text())
data=doc['opening'];ref=doc['ref']
D=np.load(T/'id541opening.npz')
vis=D['visible'];z=D['z'];peel=shown(np.concatenate([z[:1]*0-1e10,z[1:]]))
gap=np.load(T/'id541opening_gap.npy')
rgb=np.array(Image.open(T/'id541baseopen.webp').convert('RGB'))
height,width=vis.shape
colors2=np.array([[29,118,168],[253,190,62],[17,151,110],[169,74,178],[239,155,116],[235,244,245],[31,197,202],[31,197,202],[106,114,134],[28,36,53]],'u1')
knots=[0,5,10,20,30,40,45]
pal=np.array([[14,110,132],[30,167,156],[117,202,159],[246,223,132],[248,153,73],[228,80,62],[178,39,65]])
H=np.stack([np.interp(gap,knots,ch)for ch in pal.T],-1)
heat=np.where((vis==0)[:,:,None],H,colors2[vis]*.4+28).astype('u1')
img=Image.new('RGB',(1600,1204),'#F2F5F8')
d=ImageDraw.Draw(img)
def font(px,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if b else '')+'.ttc',px)
def tx(x,y,s,size=23,b=False,c='#233243',align='la'):
 d.text((x,y),str(s),fill=c,font=font(size,b),anchor=align)
def hexcol(a):return tuple(int(v) for v in a)
tx(45,21,'V54.1-B1    /    肩前深蓝色三角区来自哪里？',38,True)
tx(1550,28,'F171     正交俯视   39°  /  40°',25,True,'#1B6367','ra')
tx(45,80,'正式工程  3d0d5d53     ·     同一机位与像素中心     ·     双面几何深度测试     ·     白线标出取样区',22,False,'#587082')
crop=(190,117,381,426)
for i,(arr,title) in enumerate(zip([rgb,colors2[vis],colors2[peel],heat],['01    着装实图','02    相机首个可见面','03    移除 0937 后的下层','04    翻领至皮肤最近距离'])):
 x=45+i*382;y=181
 tx(x,136,title,24,True)
 tile=Image.fromarray(arr).crop(crop).resize((359,581), Image.Resampling.BILINEAR if i==0 else Image.Resampling.NEAREST)
 img.paste(tile,(x,y))
 lines=[(x+(u-crop[0]+.5)*359/191,y+(v-crop[1]+.5)*581/309)for u,v in data['pixel_polygon']]
 d.line(lines+lines[:1],fill='#2B3548',width=4,joint='curve');d.line(lines+lines[:1],fill='white',width=2,joint='curve')
for j,(name,code) in enumerate([('0937 翻领',0),('Facing 贴边',3),('0972 皮肤',4),('0940 衣身',2),('0943',1),('袖片',7),('白搭',5),('其他',8)]):
 x=[45,202,380,544,699,802,914,1020][j]
 d.rounded_rectangle((x,792,x+23,815),radius=4,fill=hexcol(colors2[code]),outline='#BBBBBB')
 tx(x+33,786,name,20,True)
for x in range(354):
 d.line([(1192+x,782),(1192+x,803)],fill=hexcol([np.interp(x*45/353,knots,ch)for ch in pal.T]))
for k in [0,10,20,30,40]:
 tx(1192+int(354*k/45),806,str(k),17,False,'#536877','ma')
tx(1556,806,'mm',16,True,'#536877','ra')
d.rounded_rectangle((45,853,1550,1160),radius=12,fill='#FFFFFF')
tx(73,881,'11,339 / 11,339 像素属于 0937 翻领',29,True,'#125965')
tx(73,932,'移除翻领仅用于剖查。下层是贴边 7,670、皮肤 2,094、袖片 1,071、衣身 499 与白搭 5 像素。',22)
tx(73,983,'三角区至皮肤的最近距离中位数 19.37 mm，P95 为 36.54 mm。翻领内缘处的 138、142、146 号顶点距离为 1.49–2.51 mm。',21)
tx(73,1033,'相邻的 141、145、149 号顶点已离开皮肤 25.44、36.66、37.54 mm，优先检查这一排与肩部、胸前的过渡。',22,True)
tx(73,1093,'方位角改为 38°，同一屏幕取样区内 11,333 像素为翻领、6 像素为贴边。所示区域只反映该视角的局部情况。',20,False,'#52697E')
img.save(T/'id541-inspection.png')
