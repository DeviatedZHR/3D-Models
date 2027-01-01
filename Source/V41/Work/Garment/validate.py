"""Validate every embedded source, overlay bounds, input labels and camera records."""
import json,hashlib,base64,re,struct
from html.parser import HTMLParser
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'Review'
class Check(HTMLParser):
 def __init__(self):
  super().__init__()
  self.sources=[];self.ids=set();self.labels=set();self.legends=set();self.co=False;self.n=0;self.outliers=0
 def handle_starttag(self,tag,attrs):
  t=dict(attrs)
  if tag=='input':
   assert t['id'] not in self.ids
   self.ids.add(t['id'])
  if tag=='label':
   self.labels.add(t['for'])
  if tag=='img':
   self.sources.append(t['src'])
   self.co=int(t['width'])
   assert self.co==int(t['height'])
  if tag=='svg':
   assert t['viewbox']==f'0 0 {self.co} {self.co}'
  if tag=='path':
   self.n+=1;self.legends.add(t['class'])
   vals=[float(x)for x in re.findall(r'-?\d+\.\d+',t['d'])]
   assert len(vals)%4==0
   if min(vals)<0 or max(vals)>self.co:self.outliers+=1
 def finish(self):
  assert self.labels==self.ids and len(self.ids)==52 and len(self.sources)==25
  assert self.legends=={'gc-hand','gc-cloth','gc-self','gc-sleeve'}
  print('25 PNG, 52 controls,',self.n,'SVG paths;',self.outliers,'paths touch canvas bounds')
checks=[]
for n in ['garment-links','garment']:
 x=Check();x.feed((p/(n+'.html')).read_text('utf8'));x.close();x.finish();checks.append(x)
data=json.loads((p/'garment/metrics.json').read_text('utf8'))
for name,embedded in zip(checks[0].sources,checks[1].sources):
 path=p/name
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()==data['png_sha256'][path.name]
 assert embedded.startswith('data:image/png;base64,')and base64.b64decode(embedded.split(',',1)[1],validate=True)==b
 assert b.startswith(b'\x89PNG\r\n\x1a\n')and b.endswith(b'IEND\xaeB\x60\x82')
 w,h=struct.unpack('>II',b[16:24])
 c=data['detail_camera'if 'detail'in name else'camera'][str(int(path.stem.split('_')[1]))]
 assert (c['width'],c['height'])==(w,h)
assert not (p/'garment/A_1344.png').exists()
print('Embedded images, raw PNG hashes, camera resolution and F1344 omission checked.')
