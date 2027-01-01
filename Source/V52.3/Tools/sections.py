from pathlib import Path
import numpy as np,json,sys
D=Path(__file__).resolve().parents[1]
tmp='--draft' in sys.argv
def sec(p,f,t,c=2):
 v=p[f];lo=v[:,:,c]<t;v=v[lo.any(1)&~lo.all(1)]
 a=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3)
 ok=(a[:,c]<t)!=(b[:,c]<t)
 a=a[ok];b=b[ok]
 return (a+(b-a)*((t-a[:,c])/(b[:,c]-a[:,c]))[:,None]).reshape(-1,2,3)
def cross(v,x):
 a,b=v[:,0],v[:,1];s=(a[:,0]<x)!=(b[:,0]<x)
 a,b=a[s],b[s]
 return np.sort(a[:,1]+(b[:,1]-a[:,1])*(x-a[:,0])/(b[:,0]-a[:,0]))
def co(a):return np.asarray(a).round(4).tolist()
def n(x):return round(float(x),2)
def gen(key):
 a=np.load(D/('Temp/all-'+key+'.npz' if tmp else 'Mapping/'+key+'.npz'))
 def geom(i):return a[i+'_p']*1000.,a[i+'_f']
 def radial(id,degrees):
  p,f=geom(id)
  p=p.astype(float);p[:,1]-=18.1663880841
  t=np.deg2rad(degrees);c,s=np.cos(t),np.sin(t)
  p[:,:2]=p[:,:2]@np.array([[c,s],[-s,c]])
  l=sec(p,f,0,1)[:,:,[0,2]]
  return l[(l[:,:,0].mean(1)>40)&(l[:,:,1].max(1)>1280)&(l[:,:,0].min(1)<230)]
 def front(i):
  l=sec(*geom(i),1260)[:,:,[0,1]]
  return l[(l[:,:,1].min(1)<-46)&(abs(l[:,:,0]).min(1)<105)]
 out={}
 for ang in [0,45]:
  collar=radial('0937',ang);skin=radial('0972',ang);sleeve=radial('0938',ang)
  lo,hi=collar[:,:,0].min(),collar[:,:,0].max()
  x=hi-5
  section=cross(collar,x)
  q=dict(blue=co(collar),skin=co(skin),sleeve=co(sleeve),width=n(hi-lo),height=n(np.ptp(collar[:,:,1])),bounds=co([lo,hi]),rim=n(np.ptp(section)),ends=co([x,section.min(),section.max()]))
  if not ang:
   gap=[cross(skin,135).max(),cross(collar,135).min()]
   q.update(gap=n(gap[1]-gap[0]),gends=co(gap))
  out['angle'+str(ang)]=q
 L=[front(i)for i in ['0972','Dress','0940']]
 v=[cross(l,35).min() for l in L]
 out['chest']=dict(skin=co(L[0]),white=co(L[1]),blue=co(L[2]),ends=co(v),inside=n(v[0]-v[1]),outside=n(v[1]-v[2]))
 return out
report={key:gen(key)for pose in 'AR' for key in [pose+x for x in ['F2','G0','G1','G2','G3']]}
for k,r in report.items():
 s=r['angle0'];print(k,s['width'],s['gap'],s['rim'],r['angle45']['width'],r['chest']['outside'])
for pose in 'AR':assert report[pose+'G0']['angle0']['blue']==report[pose+'F2']['angle0']['blue']
path=D/('Temp/sections.json' if tmp else 'Audit/sections.json')
buf=json.dumps(report,separators=(',',':')).encode()
if '--verify' in sys.argv:assert path.read_bytes()==buf
else:path.write_bytes(buf)