"""Independent camera-ray check against the primary garment and body samples.
Nearest hit on each requested object only; ID raster remains authoritative for visibility.
"""
from cameras import *
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'Physics'))
from engine import skin
frames={'guide-007':[(310,358),(544,360)],'left-063':[(260,539),(254,555)]}
body=np.load(R/'Physics/Anatomy/body.npz')['faces']
def ray(key,X,Y):
 c=camera(key)
 cam=c['cam'];a=cam['yaw'];b=cam['pitch'];ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 ex=np.array([ca,sa,0]);ey=np.array([-sa*sb,ca*sb,cb]);ez=np.array(c['view'])
 x=(2*(X+.5)/860-1-cam['x'])*860*cam['span']/(790*2)
 y=(1-2*(Y+.5)/790-cam['y'])*cam['span']/2
 v=x*ex+y*ey-ez/.18
 return np.array(c['eye']),v/np.linalg.norm(v)
def hit(pos,faces,ro,d):
 p,q,r=pos[faces].transpose(1,0,2)
 q=q-p;r=r-p
 a=np.cross(d,r)
 den=(q*a).sum(axis=1)
 valid=abs(den)>1e-14;den=np.where(valid,den,1)
 w=ro-p; u=(w*a).sum(axis=1)/den
 b=np.cross(w,q);v=(b*d).sum(axis=1)/den;t=(b*r).sum(axis=1)/den
 keep=valid&(u>=0)&(v>=0)&(u+v<=1)&(t>0)
 if keep.any():
  i=np.argmin(np.where(keep,t,np.inf))
  return dict(triangle=int(i),indices=faces[i].tolist(),mm=float(t[i]*1000),bary=[1-u[i]-v[i],u[i],v[i]])
def run(folder='Stills',data='Frames',verbose=True):
 rows=[]
 for key,pts in frames.items():
  f=B.parent/data/(key+'.npz')
  if not f.is_file():continue
  with np.load(f)as ar:
   for stage in ['oldraw','oldpose','oldfinal','raw','pose','final']:
    X=ar[stage].astype(float);bodypos=ar[stage+'972'].astype(float)
    for x,y in pts:
     o,d=ray(key,x,y);h=hit(bodypos,body,o,d)
     if not h:continue
     row=dict(key=key,stage=stage,x=x,y=y,body=h,near={})
     for j in [937,938,939,940,943]:
      item=hit(X[skin.sel(j)],skin.tris(j),o,d)
      if item:
       item['behindBodyMm']=item['mm']-h['mm'];row['near'][j]=item
     rows.append(row)
     if verbose:print(key,stage,x,h['triangle'],[(j,v['indices'],round(v['behindBodyMm'],3)) for j,v in row['near'].items()])
 (B/folder/'rays.json').write_text(json.dumps(rows,indent=1),'utf8')
 return rows
if __name__=='__main__':run()

