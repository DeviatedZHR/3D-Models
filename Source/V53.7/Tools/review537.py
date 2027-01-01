from pathlib import Path
import base64,json,hashlib,cv2,numpy as np
D=Path(__file__).resolve().parents[1]
a={};b=[];hashes={};meta={}
def read(f):return (D/f).read_text('utf8')
def dumps(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
for p in sorted((D/'Review').glob('*.webp')):
 raw=p.read_bytes();h=hashlib.sha256(raw).digest()
 if h not in hashes:
  data=cv2.imdecode(np.frombuffer(raw,np.uint8),-1)
  assert data is not None and data.shape[0]>200,p
  hashes[h]=len(b);b.append(base64.b64encode(raw).decode())
 a[p.stem]=hashes[h]
assert len(a)==3722,len(a)
for n in 'V0 V1 V2 V3 K1 K2'.split():
 data=json.loads(read('Audit/'+n+'.json'))
 assert len(data['frames'])==172
 meta[n]=dict(bad={str(f):[[z[0],z[1]]for z in deals] for f,deals in data['issues']},gaps=data['gaps']['171'])
 for s,fr in [('m',range(1,171)),('a',range(1,171)),('s',range(172)),('g',range(0,360,45)),('c',range(0,360,45))]+([('x',range(172)),('d',range(5,11))]if n[0]=='K'else [('w',range(0,360,45)),('d',range(14))]):
  for f in fr:assert n+'-'+s+str(f)in a
src=read('Tools/page537.html')
for token,r in [('CUTJS',read('Tools/cut537.js')),('CUT',read('Audit/cut537.json')),('M',dumps(meta)),('A',dumps(a)),('B',dumps(b))]:
 assert '@@'+token+'@@' in src
 src=src.replace('@@'+token+'@@',r)
(D/'Temp/model.html').write_text(src,encoding='utf8')
print(len(a),len(b),len(src))
