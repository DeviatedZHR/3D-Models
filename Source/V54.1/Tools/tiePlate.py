from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
T=Path(__file__).resolve().parents[1]/'Temp'
old,new='base','trial'
R=json.loads((T/f'tieAction{new}.json').read_text());Q=json.loads((T/f'tieAction{old}.json').read_text())
assert len(R)==len(Q)==172 and all(v==0 for t in R for k,v in t.items() if k!='frame')
def counts(x):return [sum(v for key,v in r.items()if key.endswith((':Metal',':Pin',':Seat')))for r in x]
assert set(counts(Q))=={769}
im=Image.new('RGB',(1378,2100),'#EDF2F6')
d=ImageDraw.Draw(im)
def txt(x,y,s,n,b=True,c='#1D344B',a='la'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if b else '')+'.ttc',n),anchor=a,fill=c)
def img(src,box,x,y,w=638):
 a=Image.open(T/src).convert('RGBA').crop(box)
 b=Image.new('RGB',a.size,'#3F4145');b.paste(a,mask=a.getchannel('A'))
 im.paste(b.resize((w,round(w*b.height/b.width)),Image.Resampling.LANCZOS),(x,y))
txt(36,22,'V54.1   /   胸扣正中的双缎带',44)
txt(1341,37,'F171    局部试装',30,True,'#0F6963','ra')
txt(36,95,'两个带头从小环下穿入，沿中央压针两侧垂下。蓝带根部移至主扣背面。',29,False)
txt(36,158,'原 B1    ·    970a598f',31)
txt(704,158,'本轮丝带调整    ·    局部测试',31,True,'#0D6862')
for i,tag in enumerate([old,new]):
 x=36+i*668
 img(f'tieAngle{tag}.webp',(0,36,638,698),x,219)
 img(f'tieTop{tag}.webp',(6,115,644,484),x,945)
 img(f'tieFront{tag}.webp',(31,60,669,554),x,1378)
txt(36,891,'正对扣面    /    小环、压针和带头',27)
txt(36,1323,'正面    /    沿用原有扣件、丝带纹样和下摆',27)
txt(36,1902,'172 整帧检查',31)
txt(1341,1904,'丝带与金属件相交    172 帧 → 0 帧',30,True,'#0D6862','ra')
txt(36,1966,'三条缎带之间也未检出穿插。首排按反馈图估算视角，两版采用同机位、同灯光。',25,False)
txt(36,2023,'仅展示 970a598f 上的丝带局部试装，未合并同期其他修改。三排均为 Blender 渲染。',24,False,'#50687E')
im.save(T/'tiePlate.png')
im.resize((640,975),Image.Resampling.LANCZOS).save(T/'tieSmall.png')
