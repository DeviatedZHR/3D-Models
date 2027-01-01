"""Read back the final, shipped WebGL bytes. Verify them against the values consumed by the measurement suite."""
import sys,json,struct,gzip,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;Q=P.parent
site=Q/'Site/assets'
def digest(p):
 with p.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def body():
 path=site/'anatomy.gz'
 b=gzip.decompress(path.read_bytes());assert b[:4]==b'KFB7' and int.from_bytes(b[4:8],'little')==156
 key=hashlib.sha256(b[24:]).digest()[:16];assert key==b[8:24]
 pos=24;audit={}
 for name in ['body','shorts']:
  n,m=struct.unpack_from('<II',b,pos);pos+=8
  data=dict(np.load(Q/'Anatomy'/(name+'.npz')))
  for field,count,dtype in [('pos',n*3,'<f4'),('faces',m*3,'<u4'),('ids',n*4,'u1'),('weights',n*4,'<f4')]:
   read=np.frombuffer(b,dtype,count,pos)
   assert np.array_equal(read,data[field].ravel()),(name,field)
   pos+=read.nbytes
  attr=np.frombuffer(b,'u1',8*n,pos).reshape(-1,8);pos+=attr.nbytes
  assert np.array_equal(attr[:,4],data['region']if name=='body'else np.full(n,16))
  edges=np.frombuffer(b,'u1',4*m,pos).reshape(-1,4);pos+=edges.nbytes
  assert np.count_nonzero(edges[:,:3]==0)==len(data['quad'])*2
  audit[name]=dict(n=n,m=m,quads=len(data['quad']),sha256=digest(Q/'Anatomy'/(name+'.npz')))
 assert len(b)==pos
 return key,audit
def match():
 layout,mesh=body()
 results={}
 def take(key,n,folder,source):
  auto=P/'Final/Auto'/(key+'.npz');layer=P/'Final/Layers'/(key+'.npz')
  inputs=json.loads(str(np.load(layer)['source']));inputs2=json.loads(str(np.load(auto)['source']))
  delta=Q/'Anatomy/Delta'/(key+'.npz')
  assert inputs[key+'.npz']==inputs2['delta']==digest(delta)
  assert inputs[key+'.bin']==inputs2['motion']==digest(source/(key+'.bin'))
  for name in ['body','shorts']:assert inputs[name+'.npz']==mesh[name]['sha256']==inputs2[name]
  if key!='legacy':
   assert gzip.decompress((folder/(key+'.gz')).read_bytes())==(source/(key+'.bin')).read_bytes()
   for phase in ['pose','collision','caps']:
    k=key+'-'+phase+'.gz';digest0=digest(folder/k)
    assert digest0==digest(Q/'SolverOutput'/k)
    if phase!='caps':assert digest0==inputs[k]
    inputs[k]=digest0
  else:
   for file in ('full.gz','turn.gz','full-contact.gz','turn-contact.gz','legacy-overlay.gz'):
    assert digest(site/file)==inputs[file]
  path=folder/(key+'-body.gz')
  b=gzip.decompress(path.read_bytes())
  assert b[:4]==b'KFD7' and b[16:32]==layout
  h,nb,ns=struct.unpack_from('<III',b,4);assert h==n
  p=32;v=dict(np.load(delta))
  diff={}
  for name,count in [('body',nb),('shorts',ns)]:
   idx=np.frombuffer(b,'<u4',count,p);p+=idx.nbytes
   assert np.array_equal(idx,v[name+'_idx'])
   off=np.frombuffer(b,'<i2',n*count*3,p).reshape(n,count,3);p=(p+off.nbytes+3)&~3
   assert np.array_equal(off,np.rint(v[name]*1.e5)),(name,key)
   diff[name]=0.
   for i in range(0,n,16):diff[name]=max(diff[name],float(np.max(np.abs(off[i:i+16]*.01-v[name][i:i+16].astype('d')*1e3),initial=0)))
  assert p==len(b)
  results[key]=dict(frames=n,web_SHA256=digest(path),input=inputs,maxAxisRoundoff_mm=diff)
 for group,sub in [('lab','Motion'),('cross','Check'),('moves','Research/moves'),('trial','Blind')]:
  for item in json.loads((site/group/'clips.json').read_bytes()):
   take(item['id'],item['frames'],site/group,Q/sub)
 take('legacy',673,site,Q/'Show')
 data=dict(layout=layout.hex(),mesh=mesh,tracks=results)
 assert set(results)=={p.stem for p in (P/'Final/Auto').glob('*.npz')}
 (P/'web-replay.json').write_text(json.dumps(data,indent=1),'utf8')
 print(len(results),'tracks',max(max(rec['maxAxisRoundoff_mm'].values())for rec in results.values()))
if __name__=='__main__':match()

