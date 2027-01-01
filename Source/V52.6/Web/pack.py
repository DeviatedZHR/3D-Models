"""Pack V52.6 into an offline HTML read-only viewer. Use --fixture for UI development."""
import argparse, base64, hashlib, json, struct
from pathlib import Path
D=Path(__file__).resolve().parents[1]
WEB=D/'Web'
AP=argparse.ArgumentParser()
AP.add_argument('--fixture',action='store_true')
AP.add_argument('--verify',action='store_true')
AP.add_argument('--winner',choices=['K1','K2','K3'],default='K3')
AP.add_argument('--crop',type=float,nargs=4,default=[38,947,960,760])
opt=AP.parse_args()
prev=D.parent/'V52.5'
out=D/'Delivery'
work=D/'Temp'
labels=['H0','H21','K1','K2','K3','P1','P2','P3']
cameras={'R':['front','detail','l45','r45','side','l90','r90','tilt','0','35','-35','90','180','match'],
         'A':['front','0','35'],'U':['front','0','35']}
def dims(b):
 if b.startswith(b'\x89PNG\r\n\x1a\n'):
  return struct.unpack_from('>II',b,16)
 assert b[:4]==b'RIFF' and b[8:12]==b'WEBP' and len(b)==int.from_bytes(b[4:8],'little')+8
 if b[12:16]==b'VP8X':
  return tuple(1+int.from_bytes(b[j:j+3],'little') for j in [24,27])
 if b[12:16]==b'VP8L':
  v=int.from_bytes(b[21:25],'little')
  return (1+(v&16383),1+((v>>14)&16383))
 assert b[12:16]==b'VP8 '
 w,h=struct.unpack_from('<HH',b,26)
 return w&16383,h&16383
imgs={};sizes={}
def add(key,p):
 data=p.read_bytes()
 assert len(data)>3000,p
 wh=dims(data)
 assert min(wh)>200,p
 imgs[key]='data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(data).decode()
 sizes[key]=wh
for pose,views in cameras.items():
 for angle in views:
  for part in labels:
   name=pose+part+'-'+angle
   if opt.fixture:
    standin={'H0':'H0','H21':'H21','K1':'H2','K2':'H0','K3':'H21','P1':'H0','P2':'H2','P3':'H21'}[part]
    path=prev/'Review'/(pose+standin+'-'+angle+'.webp')
   else:path=D/'Review'/(name+'.webp')
   add(name,path)
  assert len({sizes[pose+part+'-'+angle] for part in labels})==1,(pose,angle,'inconsistent pixel dimensions')
assert len(imgs)==160
for n,title in [('sizes','尺寸剖面'),('fits','贴合剖面')]:
 add(n,prev/'Delivery/基石少女-V52.5-胸扣剖面.png' if opt.fixture else out/('基石少女-V52.6-'+title+'.png'))
add('reference',D/'References/ref6.png')
crop=[311,1186,380,350] if opt.fixture else opt.crop
w,h=sizes['RH21-match']
assert all(x>0 for x in crop[2:]) and abs((w/h)/(crop[2]/crop[3])-1)<.007,('match and crop aspect ratio',w,h,crop)
assert sizes['reference']==(1280,1707),sizes['reference']
if not opt.fixture:
 assert (w,h)==(1440,1140),('unexpected registration render',w,h)
metrics={}
for p in [D/'Audit/projection.json',D/'Audit/scale.json',work/'scale.json']:
 if not p.is_file():continue
 raw=json.loads(p.read_text('utf8'))
 if raw.get('crop')!=opt.crop:continue
 for code in labels:
  row=raw['stats'].get('R'+code,{})
  columns=('ratio','areaVsH0','white_field_px')
  if all(k in row for k in columns):
   metrics[code]=[round(float(row[k]),2) for k in columns]
 break
cfg=dict(cameras=cameras,codes=labels,pick=opt.winner,crop=crop,dims=sizes,draft=opt.fixture,metrics=metrics)
cfg['delta']=json.loads((D/'Audit/delta.json').read_bytes())
assert cfg['delta']['sha256']==json.loads((D/'Audit/build.json').read_bytes())['sha256']
template=(WEB/'reader.html').read_text('utf8')
assert template.count('@@ASSETS@@')==template.count('@@CONFIG@@')==1
html=template.replace('@@CONFIG@@',json.dumps(cfg,separators=(',',':'))).replace('@@ASSETS@@',json.dumps(imgs,separators=(',',':')))
dest=work/'web-fixture.html' if opt.fixture else out/'基石少女-V52.6-胸扣试衣室.html'
raw=html.encode()
if opt.verify:
 assert dest.read_bytes()==raw,'Contents have changed'
else:dest.write_bytes(raw)
print('VERIFIED' if opt.verify else 'PACKED',dest.name,len(imgs),len(raw),hashlib.sha256(raw).hexdigest())
