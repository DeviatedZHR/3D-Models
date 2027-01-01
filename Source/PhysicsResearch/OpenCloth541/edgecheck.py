"""Extra edge-edge proximity check on the extracted triangle connectivity.
Given the separate vertex-to-face upper bound, test all possible closer interior line-line pairs.
"""
from proxy import *
from pose import displace
import numba as nb,csv,time
@nb.njit(cache=False)
def upper(a,b,c,d,limit):
 best=limit*limit
 l=np.minimum(c,d)-limit;h=np.maximum(c,d)+limit
 u=b-a;v=d-c;aa=(u*u).sum(axis=1);cc=(v*v).sum(axis=1)
 for i in range(len(a)):
  lo=np.minimum(a[i],b[i]);hi=np.maximum(a[i],b[i])
  for j in range(len(c)):
   if lo[0]>h[j,0] or hi[0]<l[j,0] or lo[1]>h[j,1] or hi[1]<l[j,1] or lo[2]>h[j,2] or hi[2]<l[j,2]:continue
   wx,wy,wz=a[i,0]-c[j,0],a[i,1]-c[j,1],a[i,2]-c[j,2]
   ab=u[i,0]*v[j,0]+u[i,1]*v[j,1]+u[i,2]*v[j,2]
   uw=u[i,0]*wx+u[i,1]*wy+u[i,2]*wz
   vw=v[j,0]*wx+v[j,1]*wy+v[j,2]*wz
   den=aa[i]*cc[j]-ab*ab
   if den<=1.e-14:continue
   s=(ab*vw-cc[j]*uw)/den;t=(aa[i]*vw-ab*uw)/den
   if s<=0 or s>=1 or t<=0 or t>=1:continue
   d2=(wx+s*u[i,0]-t*v[j,0])**2+(wy+s*u[i,1]-t*v[j,1])**2+(wz+s*u[i,2]-t*v[j,2])**2
   if d2<best:best=d2
 return best**.5
def run():
 data=[load(k) for k in ['in','out']]
 x=np.load(T/'fit.npz')['features'];cache={}
 def edge(k,f):
  tag=(k,hash(f.tobytes()))
  if tag not in cache:
   f=f[data[k][0][-1,f,2].max(1)<965]
   cache[tag]=edges(f)[0]
  return cache[tag]
 def gap(v,f,y,g,r):
  i=edge(0,f);j=edge(1,g)
  return upper(v[i[:,0]].astype('d'),v[i[:,1]].astype('d'),y[j[:,0]].astype('d'),y[j[:,1]].astype('d'),r)
 R=base/'Results'
 tt=time.perf_counter();rows=[]
 cases=sorted([r for i in range(2)for r in csv.DictReader(open(R/f'dense{i}.csv'))],key=lambda r:float(r['t']))
 assert len(cases)==1369
 # A global minimum must be among pairs within 1.62 mm. Cap the search there.
 for r in cases:
  j=round(float(r['t'])*8)
  if j%8:
   with np.load(T/'sub'/(str(j)+'.npz'))as a:v,f,y,g=a['in'],a['in_f'],a['out'],a['out_f']
  else:
   i=j//8;v,f,y,g=data[0][0][i],frame(data[0][1],i),data[1][0][i],frame(data[1][1],i)
  a=gap(v,f,y,g,min(1.62,float(r['base_vf'])))
  b=gap(v,f,y+displace(y,x),g,min(1.62,float(r['pose_vf']))) if float(r['peak_mm'])>0 else a
  rows.append([j/8,round(a,6),round(b,6)])
  if j%300==0:print(j,round(time.perf_counter()-tt,1),flush=True)
 np.savetxt(R/'near_edges.csv',rows,delimiter=',',header='frame,base_capped_1p62,pose_capped_1p62',comments='',fmt='%.6f')
 for k in [1,2]:
  print('edge plus vf',min(rows,key=lambda r:r[k]),sum(r[k]<1 for r in rows))
if __name__=='__main__':run()