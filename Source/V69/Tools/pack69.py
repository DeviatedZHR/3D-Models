"""Ship only X2 primary skinned poses. Secondary state is never encoded."""
from pathlib import Path
import numpy as np,base64,gzip,json,hashlib
base=Path(__file__).resolve().parents[1];p=base/'Temp';o=base.parent/'V62'
read=lambda f:json.loads(f.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=read(o/'Audit/build-X2.json')
assert a['sha256']==sha(o/'Blender/基石少女-V62-X2.blend')==read(base/'Audit/greet.json')['source']
s=np.load(o/'Temp/surface-X1.npz');e=np.load(o/'Temp/extra-X1.npz')
src=s['src'];rest=s['rest'];weights=e['weight'];parts=read(o/'Temp/parts-X1.json')
ids=np.zeros(len(rest),bool);ids[src]=True
for name,i,j,*_ in parts:
 if name.startswith('K2 / 0009'):
  t=np.clip((rest[i:j,2]-1.4339)/.0101,0,1);weights[i:j]=t*t*(3-2*t)
# Retain all actor indices including vertices serving as anchors, but omit chair geometry.
chair=np.zeros(len(rest),bool)
for name,i,j,*_ in parts:
 if name.startswith('P1'):chair[i:j]=True
assert not ids[chair].any()
meta=dict(source=a['sha256'],parts=parts,n=len(rest),prim=int(s['prim']),pose=[],arrays={},clips=[],scale=32100,offset=.96,blocks=[])
body=bytearray()
def put(k,arr):
 body.extend(bytes((-len(body))%4));meta['arrays'][k]=[len(body),arr.size]
 body.extend(arr.tobytes())
put('src',src.astype('<u4'));put('ix',s['ix'])
for key in ('color','ao','uv'):put(key,s[key])
put('bind',rest);put('weight',weights);put('right',e['eye'][0]);put('up',e['eye'][1])
def data(b):return base64.b64encode(gzip.compress(b,compresslevel=4,mtime=0))
(p/'mesh.dat').write_bytes(data(body));(p/'mesh.bin').write_bytes(body)
import sys
import shutil
prior=read(base.parent/'V68/Temp/web.json')
assert all(prior[k]==meta[k] for k in ('scale','offset','source'))
titles=[('greet','招手'),('talk','交谈'),('bow','致意'),('bend','取物'),('turn','转步'),('seat','落座'),('idle','倾听'),('soft','轻步'),('drink','饮水')]
meta.update(version='69',preview='--preview' in sys.argv,travel=[],debug=[])
for key,title in titles:
 file=base.parent/'V64/Temp/greet.npy' if key=='greet' else base.parent/'V64/Temp/takes-poise.npy' if key=='idle' else base/'Temp/takes-soft.npy' if key=='soft' else (base.parent/'V65/Temp' if key in ('turn','seat') else base/'Motion/Temp')/('takes-'+key+'.npy')
 if meta['preview'] and (not file.with_suffix('.json').exists() and key!='greet' or '--skip-'+key in sys.argv):
  file=base.parent/'V65/Temp'/('takes-'+key+'.npy')
  meta['debug'].append(key)
 q={}
 raw=np.load(file,mmap_mode='r')
 if key=='greet':
  head=e['head'];eyes=[d['eyes'] for d in a['performance']['notes']];blink=e['blink']
 else:
  q=read(file.with_suffix('.json'));head=q['head'];eyes=q['eyes'];blink=q['blink']
  assert q['sample_hash']==sha(file)
  assert q['model_hash']==meta['source'] and q['fps']==24 and not q['pose']['dynamic']
 assert len(head)==len(raw)
 start=len(meta['pose']);n=len(raw)
 for i in range(n):meta['pose'].append([round(float(k),7)for k in [*head[i],*eyes[i],blink[i]]])
 clip=dict(name=key,title=title,start=start,count=n,sha=sha(file),blocks=[])
 clip['input']=str(file.relative_to(base.parent)).replace(chr(92),'/')
 # Actor translation (metres) and azimuth (radians) remain separate from local joint deformations.
 xy=np.array(q.get('root_xy',np.zeros((n,2))));yaw=np.unwrap(np.array(q.get('yaw_z',np.zeros(n))))
 assert xy.shape==(n,2) and yaw.shape==(n,)
 xy-=xy[0].copy();yaw-=yaw[0]
 motion=np.column_stack((xy,yaw));assert np.isfinite(motion).all()
 meta['travel'].extend(motion.round(7).tolist())
 meta['clips'].append(clip)
 cache=p/('compressed-'+clip['sha'])
 cache.mkdir(exist_ok=True)
 archive=cache/'chunks.json'
 prev=next((c for c in prior['clips'] if c['sha']==clip['sha']),None)
 if prev is not None or archive.exists():
  origin=base.parent/'V68/Temp' if prev else cache
  prev=prev or read(archive)
  for k in ['max_axis_mm','top','bytes']:clip[k]=prev[k]
  for lo,size,length in prev['blocks']:
   dest=start+lo-prev['start'];srcfile=origin/f'b{lo}.dat'
   assert srcfile.stat().st_size==length
   shutil.copyfile(srcfile,p/f'b{dest}.dat')
   clip['blocks'].append([dest,size,length])
  meta['blocks'].extend(clip['blocks'])
  print('verified',key,n,flush=True);continue
 err=0;total=0;last=0;fact=meta['scale'];top=0
 for lo in range(0,n,16):
  block=raw[lo:lo+16].copy();block[:,chair]=0;top=max(top,float(block[:,:,2].max()));block[:,:,2]-=meta['offset']
  assert np.abs(block).max()*fact<32765,(np.min(block),np.max(block))
  pos=np.rint(block*fact).astype('<i2')
  err=max(err,float(np.max(abs(pos.astype('f')/fact-block))))
  delta=np.empty_like(pos);delta[1:]=pos[1:]-pos[:-1];delta[0]=pos[0]-last;last=pos[-1].copy()
  delta[:,1:]=delta[:,1:]-delta[:,:-1]
  code=((delta<<1)^(delta>>15)).view('<u2')
  rawbytes=code.view('u1').reshape((-1,2)).T.tobytes();b=data(rawbytes)
  blockkey=[lo+start,len(rawbytes)//2,len(b)]
  clip['blocks'].append(blockkey);meta['blocks'].append(blockkey);total+=len(b)
  (p/f'b{start+lo}.dat').write_bytes(b);(cache/f'b{start+lo}.dat').write_bytes(b)
 clip.update(bytes=total,max_axis_mm=err*1000,top=top)
 archive.write_text(json.dumps(clip),"utf8")
 print(key,n,total,top,flush=True)
meta['seat']=read(p/'seat-geometry.json') if (p/'seat-geometry.json').exists() else {}
meta['focus']=read(p/'reach-geometry.json') if (p/'reach-geometry.json').exists() else {}
(p/'web.json').write_text(json.dumps(meta,separators=(',',':'),ensure_ascii=False),'utf8')
