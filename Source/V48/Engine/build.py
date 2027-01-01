"""Clip-independent solver -> two additive WebGL packets and body proxies."""
from contact import *
import seat,surface47
import sys,hashlib
from numba import njit
@njit(cache=True)
def normal(P,T):
 out=np.zeros_like(P)
 for i in range(len(P)):
  for a,b,c in T:
   x=P[i,b,0]-P[i,a,0];y=P[i,b,1]-P[i,a,1];z=P[i,b,2]-P[i,a,2]
   u=P[i,c,0]-P[i,a,0];v=P[i,c,1]-P[i,a,1];w=P[i,c,2]-P[i,a,2]
   for k in (a,b,c):
    out[i,k,0]+=y*w-z*v;out[i,k,1]+=z*u-x*w;out[i,k,2]+=x*v-y*u
  for j in range(len(P[i])):
   l=max(1.e-12,np.sqrt(out[i,j,0]**2+out[i,j,1]**2+out[i,j,2]**2))
   for k in range(3):out[i,j,k]/=l
 return out
def compress(data):return gzip.compress(data,3,mtime=0)
def packet(group,raw,deltas,n,id):
 bl=[];parts=[]
 for k,d in deltas.items():
  assert np.isfinite(d).all() and abs(d).max()<.32767,(k,abs(d).max())
  dx=np.rint(d*1.e5).astype('<i2')
  if not dx.any():continue
  P=raw[k];T=tris(k)
  dn=np.rint((normal(P+dx*.00001,T)-normal(P,T))*63).astype('i1')
  active=(dx.any(-1)|dn.any(-1))
  cols=np.flatnonzero(active.any(0));rows=np.flatnonzero(active.any(1))
  bl.append([group,key(k),rows.tolist(),len(cols)])
  parts.extend([(cols+sel(k).start).astype('<u4').tobytes(),dx[np.ix_(rows,cols)].tobytes(),dn[np.ix_(rows,cols)].tobytes()])
 head=json.dumps([0,n-1,bl],separators=(',',':')).encode()
 body=len(head).to_bytes(4,'little')+head+b''.join(parts)
 data=compress(body);(out/(id+'-'+group+'.gz')).write_bytes(data)
 return len(data)
def calc(anim,fps,trace=None,plane=None):
 start=time.perf_counter()
 r,b=matrices(anim)
 shell,region,body=surface47.surfaces(anim,r,b)
 raw={k:skin(r,b,k)for k in [937,938,939,940,941,942,944,946,948,949,950,951,952,953,955,956,959,960]}
 raw.update(body)
 for k in [538,539]:
  idx=samples(k,.006)
  raw[k]=skin(r,b,k,idx[xyz[sel(k)][idx,2]<1.487])
 j,L,m,caps=measure(r,b,raw,fps)
 stamp=time.perf_counter()
 m["hip_world_z"]=b[:,1,2]

 P=form(j,L,m)
 seat.form_seat(j,L,m,P)
 mid=time.perf_counter()
 m['rootpos']=b[:,1]
 if plane is not None:m['plane']=np.full(len(anim),plane)
 D,cost=solve(j,L,m,P,shell,region,trace)
 def world(d):return d@r[:,1].transpose(0,2,1)
 p={k:world(v)for k,v in P.items()}
 q={k:world(v-P[k])for k,v in D.items()}
 from stocking48 import cover
 before=time.perf_counter()
 adjust=cover(anim,{k:raw[k]+p[k]+q[k] for k in (959,960)},surface47.live)
 if trace is not None:
  for k in list(trace):trace[k]=(world(trace[k]-bind[1])+b[:,1:2]).astype('f')
  for k in [938,939,940,941,942,944,946]:
   trace['final'+str(k)]=(raw[k]+p[k]+q[k]).astype('f')
   trace['base'+str(k)]=raw[k].astype('f')
   trace['pose'+str(k)]=(raw[k]+p[k]).astype('f')
 surface47.live=None
 for k,d in adjust.items():q[k]+=d
 cost['surface_refit']=1000*(time.perf_counter()-before)/len(j)
 cost.update(skin_features=1000*(stamp-start)/len(j),pose=1000*(mid-stamp)/len(j))
 return raw,p,q,caps,m,cost
def bake(c):
 start=time.perf_counter();id=c['id'];a=read(id);n=len(a)
 assert n==c['frames']
 raw,p,q,caps,m,cost=calc(a,c['fps'],c.get('trace'),c.get('plane'))
 out.mkdir(exist_ok=True,parents=True)
 np.savez_compressed(root/'Engine'/(id+'.npz'),**m)
 (out/(id+'-caps.gz')).write_bytes(compress(caps.tobytes()))
 t=time.perf_counter()
 size=[packet('pose',raw,p,n,id),packet('collision',{k:raw[k]+p[k]for k in p},q,n,id)]
 cost['encode']=1000*(time.perf_counter()-t)/n
 log=dict(body47=surface47.report(),id=id,frames=n,sha256=hashlib.sha256(a.tobytes()).hexdigest(),size=size,offline_ms_per_frame=cost,seconds=time.perf_counter()-start,displacement_mm={key(k):float(length(q[k]+p[k]).max()*1000)for k in p})
 (root/'Engine'/(id+'.json')).write_text(json.dumps(log,indent=1))
 print(id,round(log['seconds'],2),size,[round(x,1)for x in cost.values()],[int(x)for x in log['displacement_mm'].values()],flush=True)
if __name__=='__main__':
 clips=json.loads((root/'Motion/clips.json').read_bytes())
 args=sys.argv[1:] or ['dev']
 for c in clips:
  if c['id'] in args or c['split'] in args or '--all' in args:bake(c)
