"""Counterfactual depth decomposition in the V46/47 orthographic protocol."""
from base import *
from math import ceil,floor,factorial
from pathlib import Path
import csv,itertools
import projection
import base64,zlib
GROUP=['shorts','leg','upper','white','coat','rest']
FMT=['F','view','yaw','pitch','version','pixels','visible','leg','upper','white','coat','rest','whiteFixed','mainFixed','fixed','actualFirst','p50mm','p95mm']
KEYS=[5,16,64,87,88,89,90,106,107,117,125]
if 'old'not in sys.argv:KEYS.insert(2,19)
if '--all-maps'in sys.argv:KEYS=list(range(1,126))
@njit(cache=True,nogil=True)
def depthmap(v,t,slots,objects,origin,R,w,h,spacing):
 depth=np.full((h,w,6),-1.e6,np.float32)
 ids=np.zeros((h,w,6),np.int16)
 proj=np.empty((len(v),3),'float64')
 for i in range(len(v)):
  x,y,z=v[i,0]-origin[0],v[i,1]-origin[1],v[i,2]-origin[2]
  proj[i,0]=(R[0,0]*x+R[0,1]*y+R[0,2]*z)/spacing+.5*(w-1)
  proj[i,1]=(R[1,0]*x+R[1,1]*y+R[1,2]*z)/spacing+.5*(h-1)
  proj[i,2]=R[2,0]*x+R[2,1]*y+R[2,2]*z
 for i in range(len(t)):
  a,b,c=t[i,0],t[i,1],t[i,2]
  ax,ay,az=proj[a,0],proj[a,1],proj[a,2]
  bx,by,bz=proj[b,0],proj[b,1],proj[b,2]
  cx,cy,cz=proj[c,0],proj[c,1],proj[c,2]
  xmin=max(0,ceil(min(ax,bx,cx)));xmax=min(w-1,floor(max(ax,bx,cx)))
  if xmin>xmax:continue
  ymin=max(0,ceil(min(ay,by,cy)));ymax=min(h-1,floor(max(ay,by,cy)))
  if ymin>ymax:continue
  dx,dy=bx-ax,by-ay
  ex,ey=cx-ax,cy-ay
  det=dx*ey-dy*ex
  if abs(det)<1.e-10:continue
  a1,b1,a2,b2=ey/det,-ex/det,-dy/det,dx/det
  mat=slots[i]
  for y in range(ymin,ymax+1):
   da=b1*(y-ay)
   db=b2*(y-ay)
   for x in range(xmin,xmax+1):
    p=a1*(x-ax)+da
    if p<0 or p>1:continue
    q=a2*(x-ax)+db
    if q<0 or p+q>1:continue
    z=az+p*(bz-az)+q*(cz-az)
    if z>depth[y,x,mat]:
     depth[y,x,mat]=z;ids[y,x,mat]=objects[i]
 return depth,ids
@njit(cache=True,nogil=True)
def combos(a,b):
 # At each pixel, all choices of occluding depth layers. A or B target shape fixes the denominator.
 out=np.zeros((64,2),np.int64)
 for i in range(len(a)):
  for j in range(2):
   depth=a[i,0] if j==0 else b[i,0]
   if depth<-1.e5:continue
   threshold=depth+.1
   # Each occluder restricts a single bit. Iterate the remaining subcube only.
   must=j;free=0;complete=False
   for k in range(1,6):
    x=a[i,k]>threshold;y=b[i,k]>threshold
    if x and y:complete=True;break
    if x:must+=1<<k
    if not x and not y:free+=1<<k
   out[j,1]+=1
   if complete:continue
   mask=free
   while True:
    out[mask+must,0]+=1
    if mask==0:break
    mask=(mask-1)&free
 for k in range(2,64):out[k,1]=out[k%2,1]
 return out
def shapley(m):
 a=m[:,0]/m[:,1]*100
 values=np.zeros(6)
 for i in range(6):
  bit=2**i
  for j in range(64):
   n=j.bit_count()
   if not j&bit:values[i]+=(a[j+bit]-a[j])*factorial(n)*factorial(5-n)/720.
 assert abs(values.sum()-a[-1]+a[0])<1.e-7
 return dict(source=float(a[0]),target=float(a[-1]),change=float(a[-1]-a[0]),effects=dict(zip(GROUP,values.tolist())))
def config(z,ver,c):
 t=z['collision'][0]
 ids=z['obj'][t[:,0]]
 if ver==46:
  shell=projection.support()
  own=shell
  # Original body sections and inner support.
  slots=np.where(ids==850,0,np.where(ids==849,1,np.where(np.isin(ids,[559,844,848]),2,5)))
  slots=np.r_[slots,np.full(len(own[3]),2,'i')];ids=np.r_[ids,np.full(len(own[3]),971)]
  delta={}
 else:
  path=Q/('Baseline/Anatomy' if ver==47 else'Anatomy')
  own,_,ranges=surfaces(path)
  delta=deltas(path,c['id'],ranges,c['frames'])
  t=t[~np.isin(ids,removed)];ids=z['obj'][t[:,0]]
  labels=tag_faces(own[3],own[4])
  slots=np.r_[np.full(len(t),5,'i'),np.where(labels==16,0,np.where(labels>=10,1,2))]
  ids=np.r_[ids,np.where(labels==16,973,972)]
 slots[ids==946]=3;slots[np.isin(ids,[940,944])]=4
 tri=np.vstack((t,own[3]+len(z['p']))).astype('i')
 pack=site/('v'+str(ver)) if ver<48 else OUT
 a,parts,tracks,src,info=load48(z,c,pack)
 return own,delta,tracks,(tri,slots.astype('i'),ids.astype('i')),src
def put(d,f,cols,rows):
 with (d/f).open('w',encoding='utf-8-sig',newline='')as output:
  writer=csv.writer(output);writer.writerow(cols);writer.writerows(rows)
def main(vers,workers):
 c=tracks48()['seat'];d=P/'Depth';d.mkdir(exist_ok=True)
 suffix=str(vers[-1])
 z=model.load();cfg=[config(z,n,c)for n in vers]
 a=anim48(c)[1];m=matrices(a)
 o,cam=cameras(a)
 nviews=len(angles)
 def frame(i):
  data=[];mat=m[i]
  v=skin(z['p'],z['ids'],z['w'],mat)
  for own,D,tracks,pack,src in cfg:
   u=v.copy();model.apply(u,tracks.get(i,[]))
   b=shape(skin(own[0],own[1],own[2],mat),D,i)
   data.append((np.vstack((u,b)),*pack))
  rows=[];sub=[];pairs=[];maps={}
  for j,(yaw,pitch) in enumerate(angles):
   pixels=[depthmap(*item,o[i],cam[i,j],W,H,step)for item in data]
   ref=pixels[0][0][:,:,0]
   valid=np.logical_or.reduce([dep[:,:,0]>-1e5 for dep,_ in pixels])
   ref=ref[valid];shapes=[dep[valid]for dep,_ in pixels]
   pairs.append(np.array([combos(shapes[x],shapes[y])for x,y in itertools.combinations(range(len(vers)),2)]))
   for k,ver in enumerate(vers):
    dep=shapes[k];ids=pixels[k][1][valid]
    tgt=dep[:,0];inside=tgt>-1e5;fixed=ref>-1e5;eligible=inside|fixed
    first=dep.argmax(1)
    fullID=ids[np.arange(len(ids)),first]
    second=dep[:,1:].argmax(1)+1
    z2=dep[np.arange(len(dep)),second]
    rel=z2.astype('d')-tgt
    # Protocol has a 0.1 mm allowance for co-planar sheets. Physical first ID is tracked separately.
    occ=np.where(rel<=.1,0,second)
    totals=np.bincount(occ[inside],minlength=6)
    direct=inside&(first==0)
    white=(dep[:,3]>ref.astype('d')+.1)&fixed;main=((dep[:,4]>ref.astype('d')+.1)&fixed)|white
    vals=rel[inside&(z2>-1e5)]
    rows.append([i+1,j,yaw,pitch,ver,int(inside.sum()),*totals.tolist(),int(white.sum()),int(main.sum()),int(fixed.sum()),int(direct.sum()),*np.percentile(vals,[50,95]).tolist()])
    for label,mask in [('own',inside),('v46',fixed)]:
     unique,counts=np.unique(fullID[mask],return_counts=True)
     sub.extend([[i+1,j,ver,label,o1,count]for o1,count in zip(unique,counts)])
    if i+1 in KEYS:
     idx=np.flatnonzero(valid)[eligible]
     # Arrays retain requested ID and signed depth delta on each sampled target area.
     maps[f'v{ver}_a{j}']=dict(index=idx.astype('i'),first=fullID[eligible].astype('<i2'),
       second=ids[np.arange(len(ids)),second][eligible].astype('<i2'),zDiff=np.where(inside&(z2>-1.e5),rel,np.nan)[eligible].astype('f'),
       fixed=np.where(fixed&(z2>-1.e5),z2-ref,np.nan)[eligible].astype('f'),target=inside[eligible],old=fixed[eligible])
   del pixels
  if maps:
   np.savez_compressed(d/f'seat-{suffix}-F{i+1:03d}.npz',**{k+'_'+f:v for k,row in maps.items()for f,v in row.items()})
  return rows,sub,np.array(pairs)
 with ThreadPoolExecutor(workers)as pool:result=[frame(0),*pool.map(frame,range(1,len(a)))]
 rows=sum([k[0]for k in result],[]);sub=sum([k[1]for k in result],[])
 put(d,'direct'+suffix+'.csv',FMT,rows);put(d,'first'+suffix+'.csv',['F','view','version','mask','firstID','px'],sub)
 blocks=np.stack([k[2]for k in result])
 np.savez_compressed(d/('counterfactual'+suffix+'.npz'),counts=blocks,versions=vers)
 analysis={}
 for j,(x,y) in enumerate(itertools.combinations(vers,2)):
  k=str(x)+'_'+str(y)
  analysis[k]=[shapley(subset)for subset in [*blocks[:,:,j].sum(0),blocks[:,:,j].sum((0,1))]]
  print(k,'frontDown',analysis[k][2],flush=True)
 for k,v in enumerate(vers):
  stats=np.array(rows)[k::len(vers),5:15].reshape(-1,8,10)
  if v==46:
   A=np.load(Q/'QA/V46/seat-projection.npz')['data']
   cmp=A[:,:,[0,3,1,2,0]]
  else:
   src=Q/'Validation/Results' if v==47 else P/'Final'
   if not (src/'Layers/seat.npz').exists():continue
   A=np.load(src/'Layers/seat.npz')['projections']
   cmp=A[:,:,[0,3,17,18,16]]
  err=stats[:,:,[0,1,7,8,9]]-cmp
  print('validation',v,abs(err).sum((0,1)),np.max(abs(err)),flush=True)
  assert abs(err).max()<1.e-6,(v,np.where(err!=0)[0][:5])
 (d/('effects'+suffix+'.json')).write_text(json.dumps(analysis,indent=1),'utf8')
if __name__=='__main__':main([46,47]if 'old' in sys.argv else [46,47,48],4)

