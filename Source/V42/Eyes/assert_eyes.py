"""Run after each export. Require the exact V42 approved rest positions and eyelid sag in the same topology."""
import gzip,json,numpy as np,struct,sys
from pathlib import Path
p=Path(__file__).resolve().parent
glb=Path(sys.argv[1])if len(sys.argv)>1 else p.parent/'Site/assets/character.glb.gz'
b=glb.read_bytes()
if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
assert b[:4]==b'glTF'
L=struct.unpack_from('<I',b,12)[0]
js=json.loads(b[20:20+L])
assert js['bufferViews'][0]['byteStride']==36 and js['bufferViews'][0].get('byteOffset',0)==0
lock=np.load(p/'lock.npz')
pts=np.ndarray((int(lock['n']),3),'<f4',b,offset=28+L,strides=(36,4))
for t in ('10','12','422','423'):
 j,n=lock[t+'range'];idx=lock[t+'map']
 d=pts[j:j+n]
 mm=np.max(np.abs(d-lock[t+'base'][idx]))*1e3
 print(t,'max axis deviation mm',mm)
 assert mm<.001
 if t in ('422','423'):
  f=np.zeros_like(lock[t+'base'])
  f[idx]=d
  q=f[lock[t+'line']].astype('f8')*1e3
  x=np.abs(q[:,0]);z=q[:,2]
  il=x.argmin();ih=x.argmax()
  h=z-np.interp(x,x[[il,ih]],z[[il,ih]])
  sag=h[np.abs(x-(x[il]+x[ih])/2)<=.95].mean()
  print('sag mm',sag)
  assert abs(sag-7.7677)<.125

