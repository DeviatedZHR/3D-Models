"""V50.1 short window replay. Read unmodified V50 engine in a process-local address space.
Frame labels select tests only. No rebaked V50 clothing cache enters the candidate."""
from base import *
from readout import old,anatomy,fit,fromrows,hist,write,addpanels
from tailor import copies
from engine import build,guard50,seam50,refit,stocking48,surface47
from Inner import fix
import time,contextlib,calibrate
BASE=[x.copy()for x in (xyz,ids,w)]
def apply_patch():
 with np.load(D/'patch.npz') as m:
  for k in pieces:
   for arr,tag in zip((xyz,ids,w),'PJW'):
    if tag+str(k)in m:arr[sel(k)][m['id'+str(k)]]=m[tag+str(k)]
def reset():
 for a,b in zip((xyz,ids,w),BASE):a[:]=b
# UV-split vertices must also move together in the post-Fit and post-contact state.
same=[]
for k in pieces:
 for group in copies[k]:
  g=group+sel(k).start
  if np.all(ids[g]==ids[g[0]]) and np.max(abs(w[g]-w[g[0]]))<.00002:same.append(g)
flat=np.concatenate(same);coeff=np.repeat(np.arange(len(same)),[len(i)for i in same])
def join(q):
 d=q[flat];u=np.stack([np.bincount(coeff,weights=x)for x in d.T],1)/np.bincount(coeff)[:,None]
 q[flat]=u[coeff]
 q[pairs[:,0]]=q[pairs[:,1]]
 return q
def qround(p):return np.rint(p*100000)*.00001
def instance(a,r,b):return lbs(xyz,ids,w,r,b)
def independent(a,bd,level):
 # Insert the additive skirt driver in the V50 model pose stage, before the existing gain and contact.
 R0,B0=s.matrices(a)
 orig=build.seat.form_seat
 def form(j,L,m,P):
  orig(j,L,m,P)
  for z in range(len(a)):
   r=R0[z];b=B0[z];world=(L[946][z]+P[946][z]-bind[1])@r[1].T+b[1]
   P[946][z]+=fix.skirt(world,r,b,surface47.live[z])@r[1]
 build.seat.form_seat=form
 try:raw,p,q,caps,m,cost=build.calc(a,24,plane=level)
 finally:build.seat.form_seat=orig
 guard50.add(a,{k:raw[k]+p[k]for k in (938,939)},q,bd)
 posed={k:raw[k]+(qround(p[k])if k in (938,939)else p[k])for k in p}
 guard50.tension(a,posed,q,bd)
 return p,q,m.get('estimated_seat_plane',[])
def heritage(a,frames,bd,weight,active):
 # Fixed historical Fit/contact channels are authored inputs. Re-skin and solve the clothing overlay anew.
 X=[];mid=[]
 r,b=s.matrices(a)
 for i,f in enumerate(frames):
  h=join(lbs(xyz+fit(f)*weight[:,None],ids,w,r[i],b[i]))
  mid.append(h)
  X.append(join(h+fromrows(hist()[1],index('legacy',f))*active[:,None]))
 X=np.stack(X);t={j:X[:,sel(j)]for j in [938,939,959,960]}
 out=refit.armfit(a,t);out.update(stocking48.cover(a,t))
 seam50.protect(out)
 guard50.add(a,t,out,bd);guard50.tension(a,t,out,bd)
 for j,q in out.items():X[:,sel(j)]+=qround(q)
 return mid,X
def run(folder,k,first,last,pad=4):
 t=time.monotonic();reset()
 source=stream(k);head=701 if k=='legacy'else 1
 lo=max(head,first-pad);hi=min(head+len(source)-1,last+pad)
 a=source[lo-head:hi-head+1]
 frames=list(range(lo,hi+1));r,b=s.matrices(a)
 oldrows={f:old(k,f)for f in range(first,last+1)}
 apply_patch()
 weight,active,profile=calibrate.apply()
 dest=folder.parent/'Mapping';dest.mkdir(exist_ok=True)
 if not (dest/"profile.npz").exists():np.savez_compressed(dest/"profile.npz",**profile)
 else:
  with np.load(dest/'profile.npz') as h:
   for key,v in profile.items():assert np.array_equal(h[key],v),key
 # Body-only map is invariant. Independently recompute the deformation from source skeleton.
 import tempfile
 with tempfile.TemporaryDirectory(dir=D,prefix='body-') as tmp:
  bd=Path(tmp)/'anatomy.npz'
  d=surface47.d;delta,sd=d.features(a)
  delta=np.rint(delta*100)/100000;sd=np.rint(sd*100)/100000
  np.savez(bd,body_idx=d.ix,body=delta)
  if k=='legacy':mid,end=heritage(a,frames,bd,weight,active);plane=[]
  else:p,q,plane=independent(a,bd,calibrate.support(k))
  for f,dst in oldrows.items():
   z=f-lo;aa=anatomy(k,f,r[z],b[z])
   err=float(np.max(abs(aa[972][1][d.ix]-delta[z])))
   assert err<.000011,err
   aa[972][1][d.ix]=delta[z];aa[973][1][:]=sd[z]
   raw=instance(a[z],r[z],b[z]);ft=None
   if k=='legacy':pose=mid[z];final=end[z];ft=fit(f)*weight[:,None]
   else:
    pose=raw.copy()
    for j,v in p.items():pose[sel(j)]+=qround(v[z])
    final=pose.copy()
    for j,v in q.items():final[sel(j)]+=qround(v[z])
   for label,u in zip(('raw','pose','final'),(raw,pose,final)):
    dst[label]=join(u)
    addpanels(dst,label,k,f,r[z],b[z],aa,None if label=='raw'else ft,fix.fix975)
   write(k,f,dst,folder)
 item=dict(clip=k,start=first,end=last,context=[lo,hi],seconds=round(time.monotonic()-t,3),estimated_plane_m=np.asarray(plane)[first-lo:last-lo+1].tolist(),body_check_m=err)
 print(item,flush=True);return item
SHORT=[('guide',7,7),('guide',38,38),('overhead',26,26),('seat',107,107),('legacy',749,749),('young',10,10),('left',63,63)]
WINDOWS=[('guide',7,7),('guide',37,39),('overhead',25,27),('legacy',748,750),('legacy',781,781),('young',7,13),('soft',50,50),('left',62,66),('seat',64,64),('seat',106,108),('seat',117,117),('bend',77,77),('happy',47,47),('happy',52,52)]
if __name__=='__main__':
 args=sys.argv[1:];path=D/('Trial' if args else 'Frames');path.mkdir(exist_ok=True)
 runs=[]
 for c in (SHORT if args else WINDOWS):
  if not args or 'all' in args or c[0]in args:runs.append(run(path,*c))
 save(path/'log.json',runs)
