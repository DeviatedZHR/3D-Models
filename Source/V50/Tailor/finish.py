"""Apply localized ease and rebuild the two missing dorsal collar triangles.
Only the position axes and K11 index range change. Source bone streams/times stay immutable."""
from pattern import *
import struct
def finish():
 ease=np.load(R/'Lining/ease.npz')
 a=json.loads((R/'Rig/selvage50.json').read_bytes())
 f=tris(947)
 assert len(f)==655
 added=np.array([[11,10,12],[48,47,49]],dtype=int)
 lookup=np.load(R/'Rig/Blender/split.npz')['Game_0947']
 a.update(added=lookup[added].tolist(),kept=657)
 write(R/'Rig/selvage50.json',a)
 raw=bytearray(glb[base:])
 v=np.frombuffer(raw,'u1',36*meta['n'],start-base).reshape(-1,36)
 for k in (940,946,947):
  v[sel(k),:12]=(xyz[sel(k)]+ease['d'+str(k)]).astype('<f4').view('u1')
 ac=g['accessors'][pr[11]['indices']];target=offset(pr[11]['indices'])-base+ac['count']*4
 raw[target:target+24]=(added+sel(947).start).astype('<u4').tobytes()
 ac['count']+=6
 head=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
 new=struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(raw),len(head),b'JSON')+head+struct.pack('<I4s',len(raw),b'BIN\0')+raw
 (assets/'character-static.glb.gz').write_bytes(gzip.compress(new,6,mtime=0))
 for fname,packet in [('static-full.json','full.gz'),('static-model.json','motion.gz')]:
  u=json.loads((assets/fname).read_bytes());u['assetHash']=hashlib.sha256(new).hexdigest()
  u['draw'][11]['count']+=6;u['tri']+=2
  for line in u['draw'][12:]:line['start']+=6
  write(assets/fname,u)
  file=R/'Motion/Clips'/packet
  original=gzip.decompress(file.read_bytes())
  def decode(key,stride,dtype):
   b,n=u['segments'][key]
   return np.cumsum(np.frombuffer(original,'u1',n,b).reshape(stride,-1),axis=1,dtype='u1').T.copy().ravel().view(dtype)
  ix=decode('morphIds',4,'<u4');vec=decode('morphVec',6,'<i2').reshape(-1,3)
  keep=(ix>=sel(947).start)&(ix<sel(947).stop)
  vec[keep]=np.rint(vec[keep]*ease['f947'][ix[keep]-sel(947).start,None]).astype('<i2')
  z=vec.view(np.uint8).reshape(-1,6).T
  data=np.diff(z,axis=1,prepend=np.zeros((6,1),'u1')).tobytes()
  b,n=u['segments']['morphVec'];assert len(data)==n
  file.write_bytes(gzip.compress(original[:b]+data+original[b+n:],6,mtime=0))
  print(fname,u['tri'],packet,keep.sum(),hashlib.sha256(original[:b]).hexdigest())
if __name__=='__main__':finish()
