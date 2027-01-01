"""Build one offline HTML file and verify its entire asset inventory."""
from pathlib import Path
import base64,json,hashlib,sys,struct
D=Path(__file__).resolve().parents[1];out=D/'Delivery';assets={}
for p in sorted((D/'Review').glob('*.webp')):assets[p.stem]=p
assert len(assets)==99,len(assets)
for n in ['H0','H2','H21']:
 for pose in 'RAU':
  for angle in ['front','l45','r45','0','-35','35','90','180']+(['detail','macro','crown','tilt','side','l79','l90','r90','match'] if pose=='R' else []):
   assert pose+n+'-'+angle in assets
for k,name in [('cut','胸扣剖面'),('detail','正侧面特写'),('overlay','原画叠图'),('full','三姿态全身')]:
 assets[k]=out/('基石少女-V52.5-'+name+'.png')
assets['ref']=D/'References/ref6.png'
for k,p in assets.items():
 assert p.stat().st_size>10000,p
 assert p.read_bytes()[:4] in [b'RIFF',b'\x89PNG']
def url(p):return 'data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode()
tmpl=(D/'Web/reader.html').read_text('utf8')
projection=json.loads((D/'Audit/projection.json').read_bytes())
html=tmpl.replace('__CURVES__',json.dumps(projection['svg'])).replace('__ASSETS__',json.dumps({k:url(p)for k,p in assets.items()},separators=(',',':')))
dst=out/'基石少女-V52.5-胸扣对照.html'
if '--verify'in sys.argv:assert html.encode()==dst.read_bytes()
else:dst.write_bytes(html.encode())
print(dst.name,len(assets),dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())

