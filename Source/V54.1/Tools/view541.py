import sys,base64,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];data={};Q=R/'Review'
def inline(p):
 b=p.read_bytes()
 assert (p.suffix=='.webp' and b[8:12]==b'WEBP')or (p.suffix=='.png' and b[1:4]==b'PNG')
 return 'data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(b).decode()
for tag in ['A1','B1','D','X']:
 for f in [*range(172),*range(0,360,45)]:
  assert (Q/f'{tag}-m{f}.webp').exists() if f<172 else (Q/f'{tag}-v{f}.webp').exists()
 for a in Q.glob(tag+'-*.webp'):data[a.stem]=inline(a)
 assert len(list(Q.glob(tag+'-v*.webp')))==8
assert len(data)==786,len(data)
for tag in ['A1','B1','old']:
 for k in ('neck_c','neck_g','side_c','side_g','pers_g','right_c','front_c','look_c'):
  data[tag+'-fit_'+k]=inline(R/'Temp'/f'fit_{tag}_{k}.webp')
data['atlas']=inline(R/'Delivery/08-织纹图集与采样.png')
sha=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
stats=json.loads((R/'Audit/reference541.json').read_text('utf8'))['frames']
src=(R/'Tools/view541.html').read_text('utf8').replace('__STATS__',json.dumps(stats)).replace('__HASH__',sha[:8]).replace('__DB__',json.dumps(data,separators=(',',':')))
(R/'Delivery/基石少女-V54.1-八向与动作对照.html').write_text(src,'utf8')
(R/'Temp/view541.html').write_text(src,'utf8')
(R/'Temp/play541.html').write_text(src.replace('};draw();','};draw();pick(2);sel(37);'),'utf8')
print(len(data),len(src))
