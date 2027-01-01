from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1]
os.environ['NUMBA_CACHE_DIR']=str(R/'Temp/JIT')
sys.path.insert(0,str(R/'Physics'))
from engine import guard50,legacy_input,build,seam50,strain50,drive
from engine.skin import *
from publish import crop
src=R/'Temp/runC/SolverOutput'
dst=R/'Cache/SolverOutput'
def blocks(p):
 b=gzip.decompress(p.read_bytes());at=4+int.from_bytes(b[:4],'little')
 head=json.loads(b[4:at]);n=head[1]+1
 chunks={}
 for tag,name,rows,count in head[2]:
  k=int(name[-4:]);lo=at
  ii=np.frombuffer(b,'<u4',count,at)-sel(k).start;at+=count*4
  d=np.frombuffer(b,'<i2',count*len(rows)*3,at).reshape(len(rows),count,3)
  at+=d.size*3
  chunks[k]=(tag,name,rows,count,ii,d,b[lo:at])
 assert at==len(b)
 return n,chunks
def arr(chunk,n,k):
 _,_,rows,_,ii,d,_=chunk
 x=np.zeros((n,len(xyz[sel(k)]),3))
 x[np.ix_(rows,ii)]=d*.00001
 return x
def rebuild(clip):
 a=np.fromfile(R/'Motion/Clips'/f'{clip}.bin','<f4').reshape(-1,156,7)
 rr,bb=matrices(a);n=len(a)
 if clip=='legacy':
  name='legacy-overlay.gz';batch,con=legacy_input.read(a)
  batch=list(seam50.inherit(batch))
 else:
  name=clip+'-collision.gz'
  _,pose=blocks(src/(clip+'-pose.gz'))
 _,stored=blocks(src/name)
 raw={};out={}
 for k in [938,939]:
  s=sel(k)
  if clip=='legacy':
   h=np.broadcast_to(xyz[s],(673,len(xyz[s]),3)).copy()
   for j,v,u,w0 in batch:
    t=(j>=s.start)&(j<s.stop)
    if t.any():h[:,j[t]-s.start]+=v[None,t]*(w0[:,None,None].astype(float)*u)
   x=np.concatenate([drive.skin(h[i],ids[s],w[s],rr[i:i+1],bb[i:i+1],bind)for i in range(len(a))])
   for z,d in con.items():
    for j,v in d:
     t=(j>=s.start)&(j<s.stop)&~np.isin(j,seam50.pairs[:,0])
     if t.any():x[z,j[t]-s.start]+=v[t]*.00001
  else:x=skin(rr,bb,k)+arr(pose[k],n,k)
  raw[k]=x
  v=x+arr(stored[k],n,k)
  result=strain50.project(k,v)
  data=np.load(R/'Temp/runC/Anatomy/Delta'/f'{clip}.npz')
  ix=data['body_idx'];dx=data['body']
  for i in range(0,n,28):
   sl=slice(i,i+28)
   skin0=drive.lbs(drive.body,rr[sl],bb[sl]*1000)*.001
   skin0[:,ix]+=dx[sl]
   Y=result[sl];mask=guard50.shell(Y.copy(),skin0,k,1 if k==938 else -1,37 if k==938 else 64)-Y
   Y+=.94*mask
  result=strain50.project(k,result,loops=11,scale=1.87)
  out[k]=result-x
  if clip in ('rise','overhead','seat','legacy'):
   S,M,E,L,W=strain50.pattern(k)
   for U in (v,result):
    ratio=np.linalg.norm(U[:,S[E[:,0]]]-U[:,S[E[:,1]]],axis=2)/L
    print(clip,k,round(ratio.max(),3),round(np.percentile(ratio,95,axis=1).max(),2))
 temp=R/'Temp'/('sm-'+name)
 build.packet('pose' if clip=='legacy' else 'collision',raw,out,n,temp)
 _,rep=blocks(temp);stored.update(rep)
 head=json.dumps([0,n-1,[v[:4] for v in stored.values()]],separators=(',',':')).encode()
 data=len(head).to_bytes(4,'little')+head+b''.join(v[-1]for v in stored.values())
 (dst/name).write_bytes(build.compress(data))
 if clip=='legacy':
  for k,buf in [('legacy',data),('interactive',crop(data))]:
   (dst.parent/'Web'/(k+'-overlay.gz')).write_bytes(build.compress(buf))
 print('done',clip,flush=True)
for clip in sys.argv[1:]:rebuild(clip)
