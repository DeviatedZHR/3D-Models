"""V48 independent wrist, hand-depth, and material-relative slip diagnostics.
World values in mm. Signed radial error is positive if farther from the hip-knee axis."""
from pathlib import Path
import sys,os,csv,json,hashlib
P=Path(__file__).resolve().parent;Q=P.parent;S=Q/'Scratch/Blind'
S.mkdir(exist_ok=True,parents=True)
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(S/'cache')
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=[str(Q/'Validation'),str(Q/'Motion')]
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from numpy.linalg import norm
import scan,palms,retarget
from geometry import skin
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def anim(k):
 file=Q/('Check' if k=='rise' else 'Motion'if k=='seat'else'Blind')/(k+'.bin')
 return np.fromfile(file,'<f4').reshape(-1,156,7)
def motion(k):
 file=Q/('Check' if k=='rise' else 'Motion')/'control'/(('seat' if k=='wrist' else k)+'.json')
 data=json.loads(file.read_bytes());src=retarget.Bvh(Q/'Motion/sources'/data['source'])
 assert src.sha==data['sha256']
 pos,*_=retarget.source(src,retarget.mapping(src),*data['inclusive'],24)
 return {key:x*1000 for key,x in pos.items()},data
def dot(a,b):return (a*b).sum(-1)
def axis(x,a,b):
 d=b-a;t=np.clip(dot(x-a,d)/np.maximum(1.e-12,dot(d,d)),0,1);return norm(x-a-d*t[...,None],axis=-1),t
def attachment(X,T,p):
 # Exact face interior or clamped edge foot. Retain the same barycentrics in the next sample.
 V0,V1,V2=X[T].transpose(1,0,2);u=V1-V0;v=V2-V0;w=p-V0
 a=dot(u,u);b=dot(u,v);c=dot(v,v);f=dot(u,w);g=dot(v,w);d=a*c-b*b
 s=(f*c-g*b)/np.maximum(d,1.e-12);t=(g*a-f*b)/np.maximum(d,1.e-12)
 h=np.c_[1-s-t,s,t]
 distance=np.where((d>1.e-10)&(h>=0).all(1),norm(p-(V0+u*s[:,None]+v*t[:,None]),axis=1),np.inf)
 best=distance.argmin();tr=T[best];bary=h[best];bestd=distance[best]
 for j,(x,y) in enumerate([(V0,V1),(V1,V2),(V2,V0)]):
  r,l=axis(p,x,y);i=r.argmin()
  if r[i]<bestd:
   bestd=r[i];tr=T[i];bary=np.zeros(3);bary[j]=1-l[i];bary[(j+1)%3]=l[i]
 a,b,c=X[tr];nn=np.cross(b-a,c-a);nn/=max(1.e-12,norm(nn))
 return tr,bary,nn,bestd
def analyze(k):
 a=anim(k);ref=anim('seat' if k=='wrist'else k);M=scan.matrices(a)
 assert np.array_equal(a[:,0],ref[:,0])and np.array_equal(a[:,1],ref[:,1])
 body=Q/'Anatomy';q=scan.read_surface(body/'body.npz','body')
 p,ix,w,T,r=q
 t,n,ring,hand=palms.build(q)
 axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
 D=scan.deltas(body,k,{'body':slice(0,len(p))},len(a))
 assert 'body'in D
 def pose(j):
  X=scan.shape(skin(p,ix,w,M[j]),D,j)
  Y=np.vstack((X,X[ring].mean(0)))
  return X,[palms.probe(Y,t,n,h,axes)for h in hand.values()]
 first=pose(0)
 with ThreadPoolExecutor(4)as pool:data=[first,*pool.map(pose,range(1,len(a)))]
 src,meta=motion(k)
 assert len(src['handL'])==len(a)
 A=a[:,:,4:].astype(float)*1000;B=ref[:,:,4:].astype(float)*1000
 out=[]
 for side,label in enumerate('LR'):
  wrist=41+27*side;thigh=101+8*side
  mask=np.isin(r,[3,10+side])
  panel=T[mask[T].all(1)]
  p0=(A[:,wrist]+A[:,wrist+1])*.5
  s0=(src['hand'+label]+src['index'+label])*.5
  rawAxis,sT=axis(s0,src['hip'+label],src['knee'+label]);actualAxis,tT=axis(p0,A[:,thigh],A[:,thigh+2])
  rawW,_=axis(src['hand'+label],src['hip'+label],src['knee'+label])
  actualW,_=axis(A[:,wrist],A[:,thigh],A[:,thigh+2])
  delta=A[:,wrist]-B[:,wrist]
  speed=np.diff(A[:,wrist],axis=0)*24;acc=np.diff(speed,axis=0)*24
  for i,(X,probes)in enumerate(data):
   depth,cnt,idx=probes[side]
   j,bary,unit,gap=attachment(X,panel,p0[i])
   step=slide=0.
   if i+1<len(data):
    drift=p0[i+1]-p0[i]-bary@(data[i+1][0][j]-X[j])
    step=float(norm(drift));slide=float(norm(drift-unit*(unit@drift)))
   out.append(dict(clip=k,frame=i+1,side=label,source_idx=meta['inclusive'][0]+5*i,
     depth_mm=depth,inside_vertices=cnt,deepest_vertex=idx,
     sourcePalmToAxis_mm=rawAxis[i],targetPalmToAxis_mm=actualAxis[i],sourceWristToAxis_mm=rawW[i],targetWristToAxis_mm=actualW[i],deltaRadius_mm=actualAxis[i]-rawAxis[i],
     sourceThighFraction=sT[i],targetThighFraction=tT[i],
     wristX_mm=A[i,wrist,0],wristY_mm=A[i,wrist,1],wristZ_mm=A[i,wrist,2],
     deltaX_mm=delta[i,0],deltaY_mm=delta[i,1],deltaZ_mm=delta[i,2],
     deviation_mm=norm(delta[i]),stepChange_mm=norm(delta[i+1]-delta[i]) if i+1<len(a)else 0.,
     speed_mm_s=norm(speed[i])if i<len(speed)else 0.,accel_mm_s2=norm(acc[i-1])if 0<i<len(a)-1 else 0.,
     distanceToThigh_mm=gap,relativeStep_mm=step,tangentStep_mm=slide))
 return out
if __name__=='__main__':
 rows=[]
 for key in ('seat','rise','wrist'):
  R=analyze(key);rows.extend(R)
  print(key,max(d['depth_mm']for d in R),flush=True)
  for i in {'seat':[19,64,117],'rise':[13,140],'wrist':[19,64,117]}[key]:
   for d in R:
    if d['frame']==i:print(i,d['side'],[round(d[k],2)for k in ['sourcePalmToAxis_mm','targetPalmToAxis_mm','sourceWristToAxis_mm','targetWristToAxis_mm','depth_mm','deviation_mm','tangentStep_mm']])
 forw={(x['clip'],x['side'],x['frame']):x for x in rows}
 for r in rows:
  k='seat'if r['clip']=='wrist'else r['clip']
  r['pairMask']=int(all(forw.get((k,r['side'],r['frame']+j),{}).get('depth_mm',0.)>0 for j in (0,1)))
 with (P/'hands.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
 files=['Anatomy/body.npz','Motion/seat.bin','Check/rise.bin','Blind/wrist.bin','Motion/sources/cmu/14_32.bvh','Motion/sources/cmu/14_31.bvh']+['Anatomy/Delta/'+k+'.npz'for k in ('seat','rise','wrist')]
 (P/'hand-inputs.json').write_text(json.dumps({v:sha(Q/v)for v in files},indent=1),'utf8')

