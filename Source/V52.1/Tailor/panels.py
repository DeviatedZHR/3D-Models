from pathlib import Path
import json,hashlib,sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent
P={int(k[-4:]):a.astype(float)*1000 for k,a in dict(np.load(R/'V52/Fit/fit-V52.npz')).items()}
F={int(k):a for k,a in dict(np.load(R/'V51.1/Temp/tri.npz')).items() if k.isnumeric()}
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def ray(t,a,z,last=True):
 a=np.radians(float(a));V=Vector((np.sin(a),-np.cos(a),0));C=Vector((0,-14,z))
 if last:p,_,_,d=t.ray_cast(C+V*400,-V)
 else:p,_,_,d=t.ray_cast(C,V)
 if p is not None:return np.linalg.norm(np.array(p-C))
 return np.nan

def sculpt(p):
 # Keep original sleeves and all waist/upper anchor vertices. Bias front corner down and relax side flare.
 x,y,z=p.T;a=np.arctan2(x,-y-14);u=np.abs(a);r=np.hypot(x,y+14)
 low=sm(z,989,852);front=sm(u,2.34,1.10)
 dh=low*(1.+34.0*front+4.*np.sin(5*u)*front)
 dh*=1-.94*sm(u,1.18,1.48)*sm(u,1.98,1.67)
 dr=low*(2.4*front+2.4*np.cos(10*u+0.4)*front+3.6*sm(u,1.12,1.5)*sm(u,2.,1.7))
 shift=sm(z,1040,885)*sm(u,1.36,.62)
 a=a-np.sign(a)*shift*np.deg2rad(np.where(x>0,.8,2.55))
 q=np.c_[(r+dr)*np.sin(a),-(r+dr)*np.cos(a)-14,z-dh]
 q[z>=1040]=p[z>=1040]
 return q
def layer(j,theta,z,own):
 # tailored panel radius at different horizontal levels. Front and side control lines.
 levels=[785,815,850,880,930,980,1020,1060,1090,1110,1140,1160]
 r0=np.interp(z,levels,[180,174,166,159,148,138,128,115,110,108,105,103])
 rw=np.interp(z,levels,[231,222,214,204,186,171,155,135,119,113,105,105])
 k=sm(theta,24,82)
 r=(1-k)*r0+k*rw
 fold=sm(z,1110,835)
 a=np.radians(theta)
 # Broad knife-pleats, folded returns and bias-cut top flounces
 r+=3.3*sm(theta,40,55)*sm(theta,76,61)*sm(z,1080,1045)*sm(z,995,1035)
 r+=fold*(2.9*np.sin(27*a+.3)+1.15*np.sin(54*a))*(.34+.66*sm(theta,23,58))
 r+=np.interp(z,[810,950,1055,1100,1150],[6.9,5.9,4.3,2.6,1.3])*j
 if j>0:r+=sm(own,.68,1)*np.sin(np.pi*sm(own,.68,1))*(2.6+1.2*j)
 return r
def makepanel(j):
 m,n=[(65,51),(44,45),(39,44)][j]
 u,w=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m))
 # Released corners stagger at the bottom and towards the back of the train
 edge=[np.interp(u,[0,.31,.32,.68,.71,1],[802,813,778,764,789,814]),np.interp(u,[0,.26,.62,1],[945,877,895,912]),np.interp(u,[0,.34,.73,1],[1030,956,971,984])][j]
 h=[1146,1102,1083][j]-[22,17,23][j]*u
 z=h+w*(edge-h)
 start= [28+6.6*sm(z,1113,808),28.7+6.1*sm(z,1113,914),29.+5.8*sm(z,1092,949)][j]
 start+=j*3.15*sm(z,964,1053)
 stop=[78.4,70.,62.][j]-2.*w
 theta=start+(stop-start)*u
 r=layer(j,theta,z,w)
 pts=[];uv=[];faces=[];M=[]
 for offset in [0.,-.73]:
  a=np.radians(theta)
  pts.extend(np.stack([(r+offset)*np.sin(a),-(r+offset)*np.cos(a)-14,z],-1).reshape(-1,3))
  uv.extend(np.stack([u,1-w],-1).reshape(-1,2))
 N=m*n
 for row in range(m-1):
  for col in range(n-1):
   i=row*n+col
   # u increases towards +X, w towards bottom; outer winding points towards -Y
   for tri in ((i,i+n,i+n+1),(i,i+n+1,i+1)):
    faces.append(tri);M.append(1 if row==m-2 or col==0 else 0)
    faces.append([x+N for x in tri[::-1]]);M.append(2)
 border=list(range(n))+list(range(2*n-1,N,n))+list(range(N-2,N-n-1,-1))+list(range(N-2*n,0,-n))
 for x,y in zip(border,border[1:]+border[:1]):
  faces.extend([[x,y,y+N],[x,y+N,x+N]]);M.extend([1,1])
 return np.asarray(pts),np.asarray(faces,'i'),np.asarray(uv,'f'),np.asarray(M,'i')
def build():
 x={};h=sculpt(P[940]);x['coat']=(h*.001).astype('f')
 for j,key in enumerate(['Cascade','Middle','Turn']):
  v,f,uv,mat=makepanel(j);x[key+'_p']=(v*.001).astype('f');x[key+'_uv']=uv;x[key+'_f']=f;x[key+'_m']=mat
 return x
def check(x):
 C={i:tree(p*.001,F[i])for i,p in P.items() if i not in (944,951)}
 C[940]=tree(x['coat'],F[940]);names=[k[:-2]for k in x if k.endswith('_p')];hits={}
 for tag in names:C[tag]=tree(x[tag+'_p'],x[tag+'_f'])
 w=D/'White/white.npz'
 if w.is_file():
  with np.load(w) as a:
   for k in list(a):
    if k.endswith('_p'):C[k[:-2]]=tree(a[k],a[k[:-2]+'_f'])
 for i in [940,*names]:
  v,f=(x[i+'_p'],x[i+'_f'])if i!=940 else (x['coat'],F[940])
  for k,t in C.items():
   pairs=C[i].overlap(t)
   if i==k:pairs=[(a,b)for a,b in pairs if a<b and np.min(np.linalg.norm(v[f[a]][:,None,:]-v[f[b]],axis=2))>.000002]
   if i==940 and isinstance(k,int)and k!=940:
    old=tree(P[940]*.001,F[940]).overlap(t)
    pairs=list(set(pairs)-set(old))
   if pairs:
    pts=v[f[np.asarray(pairs)[:,0]]].mean(1)*1000
    hits[str(i)+'/'+str(k)]=[len(pairs),pts.min(0).round(2).tolist(),pts.max(0).round(2).tolist()]
 print('hits',hits)
 print('main z',v[:,2].min(),x['coat'][:,2].min())
 return hits
if __name__=='__main__':
 x=build();hits=check(x)
 if 'save' in sys.argv:
  np.savez_compressed(D/'Tailor/outer.npz',**x)
  (D/'Tailor/outer.json').write_text(json.dumps(hits,indent=2),'utf8')

