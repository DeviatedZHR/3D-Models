from pathlib import Path
import base64,json,hashlib,sys
r=Path(__file__).resolve().parent
def uri(k):
 a=(r/'Views'/(k+'.webp')).read_bytes()
 assert a[:4]==b'RIFF' and a[8:12]==b'WEBP'
 return 'data:image/webp;base64,'+base64.b64encode(a).decode('ascii')
views=['arm','silk','skirt','seat','rise','portrait','gesture']
frames=list(range(23,52))+list(range(56,81))+list(range(123,172))
shots={k:[uri(j+'-'+k) for j in ['B1','T3']]for k in views+['f%03d'%i for i in frames]}
metrics=json.loads((r/'Results/checks.json').read_text('utf8'))
assert metrics['T3']['outer_middle']==0
html=(r/'viewer.in').read_text('utf8').replace('@@SHOTS@@',json.dumps(shots,separators=(',',':'))).replace('@@COVER@@',shots['portrait'][1]).replace('@@STILL@@',shots['arm'][1])
(r/'基石少女-V54.1-B1-衣料动态对比.html').write_text(html,'utf8')