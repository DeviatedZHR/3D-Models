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
from scipy.ndimage import binary_dilation,binary_erosion
older=np.load(T/'id541data_e2fc.npz')
fresh=np.load(T/'id541data_9dea.npz')
for key in ['opening','opening2']:
 freshMask=np.load(T/f'id541profiles_9dea_{key}.npz')
 oldMask=np.load(T/f'id541profiles_e2fc_{key}.npz')
 assert np.array_equal(freshMask['strip'],oldMask['strip'])

assert str(fresh['sha']).startswith('9dea762c')
assert json.loads((T/'id541profiles_9dea.json').read_text())['sha']==str(fresh['sha'])
assert json.loads((T/'id541profiles_9dea.json').read_text())['views']==json.loads((T/'id541profiles_e2fc.json').read_text())['views']
pre=json.loads((T/'id541profiles_first.json').read_text())
post=json.loads((T/'id541profiles_9dea.json').read_text())
img=Image.new('RGB',(1600,1264),'#F2F5F8');d=ImageDraw.Draw(img)
tx(45,21,'V54.1-B1    /    肩前翻领的内折面收窄了多少？',37,True)
tx(1550,28,'F171     同机位     双排折面检查',25,True,'#1B6367','ra')
tx(45,84,'前一候选  3d0d5d53     ·     最终回读  9dea762c     ·     黄线标出翻领内缘向外两排三角面的可见范围',22,False,'#587082')
for i,tag in enumerate(['first','9dea','first','9dea']):
 key='opening' if i<2 else 'opening2';j='base' if tag=='first' else 'e2fc';sus=''if i<2 else '2'
 pic=np.asarray(Image.open(T/f'id541{j}open{sus}.webp').convert('RGB')).copy()
 mask=np.load(T/f'id541profiles_{tag}_{key}.npz')['strip']
 edge=mask&~binary_erosion(mask)
 pic[edge]=[255,216,73]
 crop=(183,122,392,454)if i<2 else(321,85,620,560)
 x=45+i*382;y=178
 title=('39° / 40°'if i<2 else '58° / 43°')+('    调整前'if i%2==0 else '    调整后')
 tx(x,134,title,24,True)
 tile=Image.fromarray(pic).crop(crop).resize((359,570),Image.Resampling.LANCZOS)
 img.paste(tile,(x,y))
 row=(pre if tag=='first' else post)['views'][key]
 tx(x,764,'可见中位宽   %.2f mm'%row['through_return_lip']['row_width_mm'][2],23,True,'#12685C')
 tx(x,805,'原面片中位离肤   %.2f mm'%row['tracked_roi_material']['nearest_mm'][2],21,False)
d.rounded_rectangle((45,867,1550,1228),radius=13,fill='#FFFFFF')
tx(74,892,'追踪同一批面片后，两处视角的取样中都没有离肤超过 20 mm 的点。',29,True,'#125965')
tx(74,948,'39° / 40° 追踪 11,339 个原面片点，离肤 P95 从 36.54 降至 13.12 mm；58° / 43° 追踪 30,507 点，从 36.12 降至 10.06 mm。'.replace('；','。'),22)
tx(74,1004,'黄色区域按非空像素行统计水平宽度。A1 两个机位分别为 8.42 和 10.26 mm，本次比 A1 宽 0.44 和 0.54 mm。',22)
tx(74,1062,'原屏幕取样区现在更多地显示外侧翻领，固定屏幕中位离肤分别为 24.48 和 20.03 mm，局部仍有外翻松量。',22,True)
tx(74,1131,'F171 胸肩区域逐点复核后沿用同机位着装图。测量基于正式工程 9dea762c，以重心坐标追踪同一批点。',20,False,'#556A7C')
img.save(T/'id541-9dea-inspection.png')
