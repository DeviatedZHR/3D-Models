from pathlib import Path
import json, numpy as np, gzip, struct, hashlib
base=Path(__file__).resolve().parents[1]
old=base/'Rebuild/V42/Site/assets'
dst=base/'Site/assets'
m=json.loads((old/'model.json').read_bytes())
raw=gzip.decompress((old/'character.glb.gz').read_bytes())
length=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+length])
buf=bytearray(raw[28+length:])
ps=g['meshes'][0]['primitives']
def at(k):
 a=g['accessors'][k]
 return a.get('byteOffset',0)+g['bufferViews'][a['bufferView']].get('byteOffset',0)
def idx(b):
 k=b['indices']
 return np.frombuffer(buf,'<u4',g['accessors'][k]['count'],at(k)).reshape(-1,3)
start=at(ps[0]['attributes']['POSITION'])
P=np.frombuffer(buf,'<f4',9*m['n'],start).reshape(-1,9)[:,:5].copy()
P[:,4]=1-P[:,4]
N=np.frombuffer(buf,'i1',36*m['n'],start).reshape(-1,36)[:,20:23]/127
sets={d['slot']:idx(b)for b,d in zip(ps,m['draw'])}

if __name__=='__main__':
 removed=0;start=0
 for b,d in zip(ps,m['draw']):
  a=g['accessors'][b['indices']];i=idx(b)
  mask=(i>=51939)&(i<=52024)
  if mask.any():
   assert not (mask.any(1)^mask.all(1)).any() and d['slot']==43
   cut=mask.all(1)
   removed+=cut.sum();out=i[~cut]
   print(d['name'],len(i),len(out))
   i[:len(out)]=out;i[len(out):]=0
   a['count']=d['count']=int(out.size)
   if 'min' in a:a['min']=[int(out.min())];a['max']=[int(out.max())]
  d['start']=start
  start+=d['count']
 assert removed==104
 g['asset']['generator']='Keystone V43 • skin-space clavicle response • retain V42 sparse vertex IDs'
 j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
 j+=b' '*(-len(j)%4)
 glb=struct.pack('<4s4I',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
 (base/'Export').mkdir(exist_ok=True)
 (base/'Export/Keystone43.glb').write_bytes(glb)
 (dst/'character.glb.gz').write_bytes(gzip.compress(glb,9,mtime=0))
 for f in ['model.json','full.json']:
  k=json.loads((old/f).read_bytes())
  k.update(draw=m['draw'],tri=start//3,assetHash=hashlib.sha256(glb).hexdigest(),shapeSource='V43 / V34 locked / V42 vertex IDs')
  (dst/f).write_text(json.dumps(k,ensure_ascii=False,separators=(',',':')),'utf8')
 print(start//3)

