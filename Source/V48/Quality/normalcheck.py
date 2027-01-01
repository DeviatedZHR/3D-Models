"""Independent geometry-normal delta audit (normalOS artistic offsets stay outside this measure)."""
from base import *
from depth import put
import gzip
def read(path):
 b=gzip.decompress(path.read_bytes());p=4+int.from_bytes(b[:4],'little')
 a,h,blocks=json.loads(b[4:p])
 out={}
 for g,name,rows,k in blocks:
  ids=np.frombuffer(b,'<u4',k,p);p+=4*k+6*k*len(rows)
  dn=np.frombuffer(b,'i1',3*k*len(rows),p).reshape(-1,k,3);p+=3*k*len(rows)
  for j,i in enumerate(rows):out.setdefault(i,[]).append((ids,dn[j]))
 assert p==len(b)
 return out
@njit(cache=True)
def normals(v,t):
 result=np.zeros_like(v)
 for p in t:
  a,b,c=p
  dx=v[b]-v[a];dy=v[c]-v[a]
  for j in range(3):
   m=(j+1)%3;n=(j+2)%3
   h=dx[m]*dy[n]-dy[m]*dx[n]
   result[a,j]+=h;result[b,j]+=h;result[c,j]+=h
 for i in range(len(v)):
  l=0.
  for j in range(3):l+=result[i,j]**2
  if l>1.e-12:
   scale=1./np.sqrt(l)
   for j in range(3):result[i,j]*=scale
 return result
def audit(z,key,version):
 c=tracks48()[key];n=c['frames'];M=matrices(anim48(c)[1])
 f=site/'v47'if version==47 else OUT
 parts=['pose','collision']
 paths=[f/(key+'-'+phase+'.gz')for phase in parts]
 u=[decode(path,z['obj'],n)[0]for path in paths];dn=[read(path)for path in paths]
 targets=[938,939,940,941,942,944,946,951,952,953,954,955,956,957,958]
 ids=np.flatnonzero(np.isin(z['obj'],targets));q=z['collision'][0];faces=q[np.isin(z['obj'][q[:,0]],targets)]
 t=np.searchsorted(ids,faces);idx={k:np.flatnonzero(z['obj'][ids]==k)for k in targets}
 rows=[]
 for i,m in enumerate(M):
  v=skin(z['p'],z['ids'],z['w'],m)
  t0=normals(v[ids],t)
  d=np.zeros(v.shape,'<i2')
  for j,part in enumerate(parts):
   model.apply(v,u[j].get(i,[]))
   for ii,inc in dn[j].get(i,[]):d[ii]=np.clip(d[ii]+inc,-126,127)
   real=normals(v[ids],t);calc=t0+d[ids]/63.
   a=np.linalg.norm(real,axis=1);b=np.linalg.norm(calc,axis=1)
   x=np.degrees(np.arccos(np.clip((calc*real).sum(1)/np.maximum(a*b,1e-12),-1,1)))
   for k in targets:
    ii=idx[k];ok=(a[ii]>.99)&(b[ii]>1e-8);s=x[ii[ok]]
    rows.append((version,key,i+1,part,k,len(ii),int((~ok).sum()),float(np.percentile(s,95)),float(s.max()),int((s>5).sum()),int((s>30).sum())))
 return rows
if __name__=='__main__':
 z=model.load();rows=[]
 for k in ('seat','soft'):
  for ver in (47,48):
   r=audit(z,k,ver);rows+=r
   t=[p for p in r if p[3]=='collision']
   print(k,ver,'count undefined worst95 worstmax over5 over30',sum(p[5]for p in t),sum(p[6]for p in t),max(p[7]for p in t),max(p[8]for p in t),sum(p[9]for p in t),sum(p[10]for p in t),flush=True)
 put(P,'normalFrames.csv',['version','clip','F','step','object','vertices','undefined','P95_deg','max_deg','gt5','gt30'],rows)

