from pathlib import Path
import json,base64
r=Path(__file__).resolve().parents[1]
def rd(n):return json.loads((r/'Audit'/n).read_bytes())
def web(k):
 p=('Study/'+k+'-wear0.webp'if len(k)==1 else 'Studio/'+k+'-H2_0.webp')
 return 'data:image/webp;base64,'+base64.b64encode((r/'Review'/p).read_bytes()).decode('ascii')
d=dict(neck=rd('ref16.json')['models'],data=rd('stretch.json')['native'],images={k:web(k)for k in ['D','X','C0','C3']})
(r/'Temp/board16.html').write_text((r/'Tools/board16.html').read_text('utf8').replace('__DATA__',json.dumps(d)),'utf8')

