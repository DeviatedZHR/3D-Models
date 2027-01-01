"""Full-rate stream of evaluated X1 mesh positions. One quantization, then lossless integer temporal/spatial residuals."""
import numpy as np, json,gzip,hashlib,base64
from pathlib import Path
base=Path(__file__).resolve().parents[1];p=base/'Temp'
a=json.loads((base/'Audit/build-X1.json').read_bytes())
s=np.load(p/'surface-X1.npz');xyz=np.load(p/'xyz-X1.npy',mmap_mode='r');e=np.load(p/'extra-X1.npz')
use,src=np.unique(s['src'],return_inverse=True);rest=s['rest'];weights=e['weight']
for name,i,j,*_ in json.loads((p/'parts-X1.json').read_bytes()):
 if name.startswith('K2 / 0009'):
  t=np.clip((rest[i:j,2]-1.4339)/.0101,0,1);weights[i:j]=t*t*(3-2*t)
assert np.isfinite(xyz).all()
meta=dict(source=a['sha256'],n=len(use),prim=int(s['prim']),pose=[],arrays={},scale=36000,offset=.84,blocks=[])
body=bytearray()
def put(k,arr):
 body.extend(bytes((-len(body))%4));meta['arrays'][k]=[len(body),arr.size]
 body.extend(arr.tobytes())
put('src',src.astype('<u4'));put('ix',s['ix'])
for key in ('color','ao','uv'):put(key,s[key])
put('bind',rest[use]);put('weight',weights[use]);put('right',e['eye'][0,use]);put('up',e['eye'][1,use])
for i,row in enumerate(a['performance']['notes']):
 assert abs(e['blink'][i]-row['blink'])<.00001
 meta['pose'].append([round(float(k),7)for k in [*e['head'][i],*row['eyes'],row['blink']]])
def data(b):return base64.b64encode(gzip.compress(b,compresslevel=4,mtime=0))
(p/'mesh.dat').write_bytes(data(body))
err=0;total=0;last=0;fact=meta['scale']
for lo in range(0,384,16):
 block=xyz[lo:lo+16,use,:].copy();block[:,:,2]-=meta['offset']
 assert np.abs(block).max()*fact<32765
 pos=np.rint(block*fact).astype('<i2')
 err=max(err,float(np.max(abs(pos.astype('f')/fact-block))))
 delta=np.empty_like(pos);delta[1:]=pos[1:]-pos[:-1];delta[0]=pos[0]-last;last=pos[-1].copy()
 delta[:,1:]=delta[:,1:]-delta[:,:-1]
 # zigzag and byte planes for the almost static spatial residuals
 code=((delta<<1)^(delta>>15)).view('<u2')
 raw=code.view('u1').reshape((-1,2)).T.tobytes()
 b=data(raw)
 meta['blocks'].append([lo,len(raw)//2,len(b)]);total+=len(b)
 (p/f'b{lo}.dat').write_bytes(b)
 if not lo%64:print(lo,total,flush=True)
meta['max_axis_error_mm']=err*1000
(p/'web.json').write_text(json.dumps(meta,separators=(',',':')),'utf8')
print('base64 bytes',total,'err mm',err*1000,flush=True)
