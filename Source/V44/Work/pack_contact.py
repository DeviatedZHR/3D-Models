"""Sparse per-frame positions (10 um) and signed normal deltas (1/63), no animation changes."""
from pathlib import Path
import numpy as np, gzip, json
root=Path(__file__).resolve().parents[1];assets=root/'Site/assets';work=root/'Work/Scratch'
m=json.loads((assets/'full.json').read_bytes())
import sys
data=np.load(root/'Bind'/('web_candidate.npz' if '--candidate' in sys.argv else 'web.npz'));fr=data['frames'][1:]
assert np.array_equal(fr,np.r_[701:1277,1301:1398])
pos=np.memmap(work/'cloth.bin',dtype='f4',mode='r',shape=(673,20000,3))
I=np.fromfile(work/'indices.bin',dtype='u4').reshape(-1,3)
groups={'sleeve':['0938','0939','0941','0942'],'neck':['0947'],'skirt':['0944','0946'],'lapel':['0940','0948','0951','0952','0953']}
def normal(P,T):
 A,B,C=(P[:,k] for k in T.T)
 F=np.cross(B-A,C-A);out=np.zeros_like(P)
 for k in T.T: np.add.at(out,(slice(None),k),F)
 mag=np.linalg.norm(out,axis=-1,keepdims=True)
 return out/np.maximum(mag,1.e-12)
def run():
 blocks={}
 for key in data.files[1:]:
  i,n=m['objs'][key]; j=i-84000
  assert j>=0 and j+n<=20000
  T=I[(I[:,0]>=i)&(I[:,0]<i+n)]-i;assert T.max()<n
  d=data[key][1:];assert abs(d).max()<.3276
  dx=np.rint(d*1.e5).astype('<i2');P=pos[:,j:j+n]
  dn=np.zeros_like(dx,dtype='i1')
  for s in range(0,len(fr),50):
   sl=slice(s,s+50);r=P[sl]
   dn[sl]=np.rint((normal(r+dx[sl]*np.float32(.00001),T)-normal(r,T))*63).astype('i1')
  blocks[key]=i,dx,dn
 print('encoded',list(blocks),flush=True)
 result={}
 for name,a,b in [('contacts',719,883),('full-contact',701,1276),('turn-contact',1301,1397)]:
  rows=np.flatnonzero((fr>=a)&(fr<=b))
  bl=[];parts=[]
  for key,(i,dx,dn) in blocks.items():
   x=dx[rows];y=dn[rows]
   use=(x.any(-1)|y.any(-1));cols=np.flatnonzero(use.any(0));ids=np.flatnonzero(use.any(1))
   if not len(cols):continue
   category=next(g for g,u in groups.items() if key[-4:] in u)
   bl.append([category,key,ids.tolist(),len(cols)])
   parts.extend([(cols+i).astype('<u4').tobytes(),x[np.ix_(ids,cols)].tobytes(),y[np.ix_(ids,cols)].tobytes()])
  meta=json.dumps([a,b,bl],separators=(',',':')).encode()
  body=len(meta).to_bytes(4,'little')+meta+b''.join(parts)
  encoded=gzip.compress(body,4,mtime=0)
  (assets/(name+'.gz')).write_bytes(encoded)
  result[name]=[len(encoded),len(body),[[k,len(r),nc]for g,k,r,nc in bl]]
  print(name,len(encoded),flush=True)
 (root/'Review/contact_bytes.json').write_text(json.dumps(result))
run()