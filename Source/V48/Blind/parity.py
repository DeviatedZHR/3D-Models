"""Independent comparison of local V48 streams with shipped WebGL payloads."""
import gzip,hashlib,json,struct
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
Q=P.parent
read=lambda path:gzip.decompress(path.read_bytes())
h=lambda b:hashlib.sha256(b).hexdigest()
def measure(k,folder,d,root=Q):
 disk=(root/d/(k+'.bin')).read_bytes()
 a=root/'Site/assets'/folder
 rows=json.loads((a/'clips.json').read_bytes())
 meta=next(x for x in rows if x['id']==k)
 n=meta['frames']
 assert len(disk)==n*156*7*4 and h(disk)==meta['sha256'] and disk==read(a/(k+'.gz'))
 out=dict(frames=n,bones_sha256=h(disk))
 for part in ['pose','collision','caps']:
  name=k+'-'+part+'.gz'
  b=read(a/name)
  assert read(root/'SolverOutput'/name)==b
  out[part+'_sha256_unpacked']=h(b)
 b=read(a/(k+'-body.gz'))
 assert b[:4]==b'KFD7'
 frames,x,y=struct.unpack_from('<III',b,4);assert frames==n
 at=32;diff=0.
 with np.load(root/'Anatomy/Delta'/(k+'.npz'))as data:
  for key,num in [('body',x),('shorts',y)]:
   v=data[key];idx=data[key+'_idx']
   active=np.rint(v*100000).any(axis=(0,2))
   assert num==int(active.sum()) and np.array_equal(idx[active],np.frombuffer(b,'<u4',num,at))
   at+=4*num
   z=np.frombuffer(b,'<i2',num*n*3,at).reshape(n,num,3)
   expected=v[:,active]
   assert np.array_equal(np.rint(expected*100000),z)
   diff=max(diff,float(np.abs(expected-z/100000.).max(initial=0)*1000))
   at=(at+num*n*6+3)&~3
 assert at==len(b)
 out['body_packet_sha256_unpacked']=h(b)
 out['body_and_shorts_max_axis_error_mm']=diff
 return out
if __name__=='__main__':
 cases=[('wrist','trial','Blind'),('guide','trial','Blind'),('overhead','trial','Blind'),('seat','lab','Motion'),('rise','cross','Check')]
 out={k:measure(k,f,d)for k,f,d in cases}
 assert (Q/'Research/IK/seat-ik-test.bin').read_bytes()==(P/'wrist.bin').read_bytes()
 print(len(out),'tracks',sum(t['frames']for t in out.values()),'frames',max(t['body_and_shorts_max_axis_error_mm']for t in out.values()),'mm')
 (P/'parity.json').write_text(json.dumps(out,indent=1),'utf8')

