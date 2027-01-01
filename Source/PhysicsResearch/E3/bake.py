"""Temporal crop only, both variants use fresh continuous body, shorts and garment layers."""
from lab import *
from engine import build
def pack(a):
 v=np.rint(a*1e5)
 assert np.isfinite(v).all() and np.max(abs(v),initial=0)<32767
 return v.astype('<i2')
def make(anim):
 now=time.perf_counter()
 d=drive.body_delta(anim)
 raw,p,q,_,m,cost=build.calc(anim,24)
 time1=time.perf_counter()-now
 assert p.keys()==q.keys()
 buf={};ids=[];dx=[]
 for k in p:
  net=pack(p[k]).astype(np.int32)+pack(q[k])
  assert np.max(abs(net),initial=0)<32767
  use=np.flatnonzero(net.any((0,2)))
  ids.append(use+gl.sel(k).start);dx.append(net[:,use].astype('<i2'))
 for x in ['body','shorts']:
  buf[x]=pack(d[x]);buf[x+'_idx']=d[x+'_idx']
 buf['idx']=np.concatenate(ids);buf['dx']=np.concatenate(dx,1)
 buf['plane']=m['estimated_seat_plane'];buf['seat_weight']=m['seat_contact']
 return buf,dict(seconds=time1,objects=sorted(p.keys()),ms_breakdown=cost)
def group(items):
 out={}
 for name,idx in [('dx','idx'),('body','body_idx'),('shorts','shorts_idx')]:
  ix=np.unique(np.concatenate([p[idx] for p in items]));n=sum(len(d['dx'])-margin*2 for d in items)
  u=np.zeros((n,len(ix),3),'<i2');off=0
  for d in items:
   v=d[name][margin:-margin]
   u[off:off+len(v),np.searchsorted(ix,d[idx])]=v;off+=len(v)
  out[name]=u;out[idx]=ix
 for k in ['plane','seat_weight']:out[k]=np.concatenate([v[k][margin:-margin] for v in items])
 return out
def run(prefix):
 d=P/'scratchA' if prefix=='A' else P/'data'
 d.mkdir(exist_ok=False)
 s=refs();history={}
 for clip,groups in windows.items():
  parts=[];frames=[];history[clip]=[]
  if prefix=='B':
   arr=np.load(P/'ik'/(clip+'.npz'))
  for i,(a,b,mode) in enumerate(groups):
   ix=span(a,b)
   src=motion(clip)[ix-1].copy()
   y=src if prefix=='A' else arr['padded'][i]
   z,timing=make(y)
   history[clip].append(timing);parts.append(z);frames.extend(range(a,b+1))
   print(prefix,clip,a,b,'s',round(timing['seconds'],3),flush=True)
  data={prefix+'_'+k:v for k,v in group(parts).items()}
  if prefix=='A':
   data.update(frames=frames,anim_orig=motion(clip)[np.array(frames)-1])
  else:
   data.update(dict(np.load(P/'scratchA'/(clip+'.npz'))))
   assert np.array_equal(frames,data['frames'])
   data['anim']=np.concatenate([x[margin:-margin] for x in arr['padded']])
   assert np.array_equal(data['anim_orig'][:,:36],data['anim'][:,:36])
  np.savez_compressed(d/(clip+'.npz'),**data)
 assert refs()==s
 log(d/'times.json',history)
 if prefix=='B':
  log(d/'times_orig.json',json.loads((P/'scratchA/times.json').read_bytes()))
  log(d/'references.json',s)
if __name__=='__main__':
 if len(sys.argv)!=2 or sys.argv[1] not in ['A','B']:raise SystemExit('bake.py A or bake.py B')
 run(sys.argv[1])
