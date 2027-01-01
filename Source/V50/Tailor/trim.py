"""Re-cut the stray triangular selvage; retain the garment boundary on the collar side.
Preserve all existing shape-key, UV and packet vertex addresses, isolate discarded corner IDs."""
from pattern import *
import struct
def recut():
 # 0947. Loose back triangle and broken dark diagonals that reach across the intended bare shoulders.
 dropped=np.r_[0:5,73:91,193,199:203]
 f=tris(947)
 assert len(f)==683 and set(f[90])=={81,83,84}
 old=json.loads(json.dumps(g));ac=old['accessors'][pr[11]['indices']]
 target=offset(pr[11]['indices'])-base
 raw=bytearray(glb[base:]);assert ac['componentType']==5125
 full=(np.delete(f,dropped,axis=0)+sel(947).start).astype('<u4')
 raw[target:target+full.nbytes]=full.tobytes()
 raw[target+full.nbytes:target+ac['count']*4]=bytes((ac['count']-full.size)*4)
 ac['count']=full.size
 head=json.dumps(old,ensure_ascii=False,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
 new=struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(raw),len(head),b'JSON')+head+struct.pack('<I4s',len(raw),b'BIN\0')+raw
 (assets/'character-static.glb.gz').write_bytes(gzip.compress(new,6,mtime=0))
 for fname in ('static-full.json','static-model.json'):
  u=json.loads((assets/fname).read_bytes());u['assetHash']=hashlib.sha256(new).hexdigest()
  u['draw'][11]['count']=int(full.size);u['tri']-=len(dropped)
  for line in u['draw'][12:]:line['start']-=len(dropped)*3
  write(assets/fname,u)
 lookup=np.load(R/'Rig/Blender/split.npz')['Game_0947']
 write(R/'Rig/selvage50.json',dict(triangles=lookup[f[dropped]].tolist(),slivers=dropped.tolist(),kept=len(full),cut_only=True))
 print('K11',len(full),len(dropped),'removed',lookup[f[dropped]][-4:])
if __name__=='__main__':recut()
