"""V46 Blender authoring in an independent copy. Offline, no embedded Python execution."""
import bpy,sys,json,gzip,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent;sys.path.insert(0,str(p))
from tracks import *
import pack
names=json.loads((p/'names.json').read_bytes());cols=np.load(p/'split.npz')
meta=json.loads((root/'Site/assets/full.json').read_bytes())
def unpack(file):
 b=gzip.decompress(file.read_bytes());i=4+int.from_bytes(b[:4],'little')
 a,z,groups=json.loads(b[4:i])
 for tag,k,rows,n in groups:
  offset=meta['objs'][k][0]
  col=np.frombuffer(b,'<u4',n,i)-offset;i+=n*4
  size=len(rows)*n*3
  d=np.frombuffer(b,'<i2',size,i).reshape(len(rows),n,3);i+=size*3
  yield k,rows,col,d
 assert i==len(b)
