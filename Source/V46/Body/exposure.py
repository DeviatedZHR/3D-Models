"""Estimate exposed underlayer area via full depth queries on an orthographic 2 mm grid.
No raster files are produced. Raw and automatic use identical poses and sightlines.
"""
from pathlib import Path
import sys,time,hashlib
import numpy as np
from numba import njit
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'Engine'))
from skin import *
@njit(cache=True)
def cover(depth,part,p,tri,tag):
 n=depth.shape[0]
 for i in range(len(tri)):
  a,b,c=tri[i]
  x,y,z=p[a];u,v,w0=p[b];r,s,t=p[c]
  j0=max(int(np.ceil(min(x,u,r))),0)
  j1=min(int(np.floor(max(x,u,r))),n-1)
  k0=max(int(np.ceil(min(y,v,s))),0)
  k1=min(int(np.floor(max(y,v,s))),n-1)
  if j0>j1 or k0>k1:continue
  ax=u-x;ay=v-y;bx=r-x;by=s-y;d=ax*by-ay*bx
  if abs(d)<1.e-10:continue
  for j in range(j0,j1+1):
   for k in range(k0,k1+1):
    A=((j-x)*by-(k-y)*bx)/d
    B=(ax*(k-y)-ay*(j-x))/d
    if A<0 or B<0 or A+B>1:continue
    h=z+(w0-z)*A+(t-z)*B
    if depth[j,k]<h:
     depth[j,k]=h;part[j,k]=tag[i]
def offsets(z,n):
 data=gzip.decompress(z);ln=int.from_bytes(data[:4],'little')
 first,last,layers=json.loads(data[4:4+ln]);start=4+ln
 assert first==0 and last==n-1
 for _,_,rows,v in layers:
  i=np.frombuffer(data,'<u4',v,offset=start);start+=4*v
  u=np.frombuffer(data,'<i2',3*v*len(rows),offset=start).reshape(len(rows),v,3)
  start+=9*v*len(rows)
  yield i,rows,u
def one(take,pose,fr,meta,correction,sz):
 r,h=matrices(take)
 t=I[~np.isin(np.repeat([u['kind']for u in meta['draw']],[u['count']//3 for u in meta['draw']]),[9,11])]
 results=[]
 for step,f in enumerate(fr):
  x=sum(w[:,j,None]*(np.einsum('nab,nb->na',r[f,ids[:,j]],xyz-bind[ids[:,j]])+h[f,ids[:,j]]) for j in range(4))
  for i,rows,q in correction:
   if f in rows:x[i]+=q[rows.index(f)]*.00001
  centre=h[f,1];a=(x-centre)*1000;b=(pose[step]-centre)*1000
  views=[]
  for view in range(8):
   yaw=np.pi*view/4.;pitch=(-1.)**view*np.radians(8)
   ey=np.array([np.sin(yaw)*np.cos(pitch),-np.cos(yaw)*np.cos(pitch),np.sin(pitch)])
   side=np.array([np.cos(yaw),np.sin(yaw),0])
   M=np.column_stack((side/sz,np.cross(ey,side)/sz,ey))
   off=np.array([500.23,500.37,0.])
   depth=np.full((1000,1000),-5000.);part=np.zeros((1000,1000),'u1')
   cover(depth,part,a@M+off,t,np.zeros(len(t),'u1'))
   cover(depth,part,b@M+off,faces,tags)
   views.append((np.bincount(part[part>0],minlength=7)[1:]*sz**2).tolist())
  results.append(dict(frame=f,areas_mm2=views))
 return results
shell=np.load(P/'support.npz')
poses=np.load(P/'sample_vertices.npz')
faces=shell['faces'];tags=shell['region'][faces[:,0]].astype('u1')
qa=json.loads((P/'audit.json').read_bytes())
raw='--raw'in sys.argv
report={'support_sha256':qa['support_sha256'],'mode':'raw'if raw else'auto','grid_mm':2,'samples':{}}
for c in json.loads((root/'Motion/clips.json').read_bytes()):
 id=c['id'];fr=qa['samples'][id]['selected_frames']
 take=read(id);parts=[];sources={}
 for key0 in ([]if raw else['pose','collision']):
  data=(out/(id+'-'+key0+'.gz')).read_bytes()
  parts.extend(offsets(data,len(take)))
  sources[key0]=hashlib.sha256(data).hexdigest()
 z=one(take,poses[id],fr,meta,parts,2)
 report['samples'][id]=dict(sources=sources,values=z)
 areas=np.array([d['areas_mm2']for d in z])
 print(id,areas.sum(2).max(1),areas.max((0,1)),flush=True)
(P/('exposed_raw.json'if raw else'exposed_auto.json')).write_text(json.dumps(report,ensure_ascii=False),'utf8')
