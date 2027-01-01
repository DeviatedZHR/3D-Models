from pathlib import Path
import json,base64,sys
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'Engine'))
from skin import xyz,V,sel,tris,meta,bind
def data(arr,t):
 return base64.b64encode(np.asarray(arr,t).tobytes()).decode('ascii')
def packet(p,n,f):
 a=np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel()))
 edges=np.unique(np.sort(a,axis=1),axis=0)
 return dict(p=data(p,'<f4'),n=data(n,'<f4'),edge=data(edges,'<u2'),f=data(f,'<u2'))
S=np.load(P/'support.npz');w=np.load(P/'wire_sections.npz')
meshes={0:packet(S['pos'],w['normal'],S['faces'])}
for k in [559,844,848,849,850]:
 meshes[k]=packet(xyz[sel(k)],V[sel(k),20:23].view('i1').astype(float)/127,tris(k))
planes=json.loads((P/'sections.json').read_bytes())
for key,item in planes.items():
 item['line']={k:data(w[key+'_'+k],'<f4')for k in item['parts']}
 del item['parts']
vendor=P.parent/'Site/vendor'
html=(P/'inspect.in').read_text('utf8').replace('<!--THREE-->','<script>/*'+(vendor/'LICENSE').read_text('utf8')+'*/\n'+(vendor/'three.js').read_text('utf8').replace('export default THREE;','')+'</script>')
body=html.replace('__MESHES__',json.dumps(meshes,separators=(',',':'))).replace('__PLANES__',json.dumps(planes,separators=(',',':')))
(P/'内部结构核查.html').write_text(body,'utf8')
