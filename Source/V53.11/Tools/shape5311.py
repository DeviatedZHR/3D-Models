from pathlib import Path
import numpy as np,json,sys,hashlib
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=np.load('Temp/Y0.npy',mmap_mode='r')
coat=np.load('Temp/Y0_coat.npz')
skin= P[:,len(k.v):len(k.v)+len(k.q)]
short=P[:,len(k.v)+len(k.q):]
sf=np.load('../V53.5/Temp/shorts.npz')['f']
cf=coat['f'];cv=coat['p']
gx=[np.load('../V53.10/Temp/pose'+n+'.npz')for n in 'DX']
js=gx[1]['joints']
def center(f):return js[f,[10,19]].mean(0)
def part(n,f=160):
 a=gx["DX".index(n)];return a['v'][f]-center(f),a['f'],a['part']
def sets(v,t,eps=.01):
 _,i=np.unique(np.round(v/eps).astype('i'),axis=0,return_inverse=True);i=i.ravel();a=i[t].ravel();b=i[t[:,[1,2,0]]].ravel()
 c=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(i.max()+1,i.max()+1)),directed=False)[1]
 return c[i]
def line(v,t,x,z):
 q=v[t];q=q[(q[:,:,0].max(1)>=x)&(q[:,:,0].min(1)<=x)&(q[:,:,2].max(1)>=z)&(q[:,:,2].min(1)<=z)]
 a,b,c=q.transpose(1,0,2);b=b-a;c=c-a
 det=b[:,0]*c[:,2]-b[:,2]*c[:,0];det[abs(det)<1e-8]=np.nan
 u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
 w=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])/det
 return np.unique(np.round((a[:,1]+u*b[:,1]+w*c[:,1])[(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)],2))
def layers(f):
 c=center(f);i=k.lab=='Dress'
 return {'body':(skin[f]-c,k.T),'short':(short[f]-c,sf),'dress':(P[f,:len(k.v)]-c,k.F[i[k.F].all(1)]),'coat':(cv[f]-c,cf[f])}
def refgroups(n,f=160):
 v,t,b=part(n,f);u,_,_=part(n,0);c=sets(u,t)
 tag={'X':[16,76,448,73],'D':[88,96,1,437]}[n]
 return {str(i):(v,t[(c[t]==i).all(1)])for i in tag}
l=layers(160);d=refgroups('D');x=refgroups('X');src={**l,'D88':d['88'],'D96':d['96'],'D1':d['1'],'X16':x['16'],'X76':x['76']}
def floor(n,x,y):
 v,t=src[n];a=line(v[:,[0,2,1]],t,x,y);a=a[(a>-155)&(a<-10)]
 return round(float(a.min()),2) if len(a)else None
def klayers(f,off=0):
 v,t,b=part('X',f)
 keep=(b[t]==9).all(axis=1)
 g=js[f,19:22].astype('d')-center(f);h,q,a=g;norm=lambda x:x/np.linalg.norm(x)
 z=norm(norm(h-q)+norm(a-q));y=norm(norm(h-q)-norm(a-q));x=norm(np.cross(z,y));x=x*np.sign(x[0]);M=np.stack([x,y,z],1)
 return [(skin[f]-center(f)-q)@M,k.T],[(v-q)@M,t[keep]]
def contact(f):
 u=klayers(f)
 for (v,t),r in zip(u,[skin[0],gx[1]['v'][0]]):
  a,b,c=v[t].transpose(1,0,2);b=b-a;c=c-a
  det=b[:,0]*c[:,2]-b[:,2]*c[:,0];det[abs(det)<1e-8]=np.nan
  al=(-a[:,0]*c[:,2]-(60-a[:,2])*c[:,0])/det
  be=((60-a[:,2])*b[:,0]+a[:,0]*b[:,2])/det
  ii=(al>=0)&(be>=0)&(al+be<=1)
  sy=(a[:,1]+al*b[:,1]+be*c[:,1])[ii]
  z=r[t[ii],2];zr=(z[:,0]*(1-al[ii]-be[ii])+z[:,1]*al[ii]+z[:,2]*be[ii])
  yield [(round(a,3),round(b,1)) for a,b in zip(sy,zr) if abs(a)<80]

def section(p,t,x):
 a=p[t].astype(float);a=a[(a[:,:,0].min(1)<x)&(a[:,:,0].max(1)>=x)]
 b=a[:,[1,2,0],:]
 sel=(a[:,:,0]<x)!=(b[:,:,0]<x)
 a=a[sel];b=b[sel]
 return (a+(b-a)*((x-a[:,0])/(b[:,0]-a[:,0]))[:,None])[:,1:].reshape(-1,2,2)
def sec(n,x):return section(*src[n],x)

out={};refs={}
for n in ['D88','D1','X16']:
 refs[n]=round(float(line(*src[n],76.3,33.5).max()),2)
def drape(v,t,y):
 q=line(v[:,[0,2,1]],t,76.3,y)
 q=q[(q<175)&(q>-65)]
 return round(float(q.min() if v.shape[0]==len(k.v) else q.max()),2) if len(q)else None
def profile(v,t,x):
 p=section(v,t,x)
 return p[((p[:,:,0]>-390)&(p[:,:,0]<235)&(p[:,:,1]>-190)&(p[:,:,1]<240)).all(1)].round(2).tolist()
refs['profile']={n:profile(*src[n],76.3) for n in ['D88','D1','X16']}
old=P
for tag in ['Y0','Y1','Y2','Y3']:
 P=np.load('Temp/'+tag+'.npy',mmap_mode='r');coat=np.load('Temp/'+tag+'_coat.npz')
 skin=P[:,len(k.v):len(k.v)+len(k.q)];short=P[:,len(k.v)+len(k.q):];cf=coat['f'];cv=coat['p']
 src=layers(160)
 floorline={n:[floor(n,45,y) for y in range(-130,20,4)]for n in ('body','short')}
 root={n:round(abs(floor(n,45,-74)-floor(n,45,-34)),2) for n in ('body','short')}
 posterior={n:round(float(line(*src[n],76.3,33.5).max()),2)for n in src}
 front={n:[drape(*src[n],y) for y in [-160,-200,-240,-300,-340]] for n in ('body','dress')}
 gap=[round(a-b,2) if a is not None else None for a,b in zip(front['dress'],front['body'])]
 shots={n:profile(*src[n],76.3) for n in src}
 gapk={}
 for f in range(149,167):
  ab=[]
  for r in contact(f):
   r=sorted(r,key=lambda a:a[1]);ab.append(round(float(r[1][0]-r[0][0]),3) if len(r)==2 else None)
  gapk[str(f)]=ab
 lh=[float(np.min(src[n][0][np.unique(src[n][1]),2]+center(160)[2])) for n in ['dress','coat','short']]
 delta=skin-old[:,len(k.v):len(k.v)+len(k.q)]
 displacement=np.linalg.norm(delta,axis=-1)
 maxstep=np.linalg.norm(np.diff(delta,axis=0),axis=-1)
 out[tag]=dict(profile=shots,rootline=floorline,root=root,post=posterior,front=front,gap=gap,kg=gapk,minz=np.round(lh,3).tolist(),body=dict(peak=round(float(displacement.max()),4),standing=round(float(displacement[[0,171]].max()),6),step=round(float(maxstep.max()),4),frames=displacement.max(1).round(4).tolist(),outside=round(float(displacement[:,skin[0,:,2]>1080].max()),5)))
 print(tag,root,posterior,gap,gapk['150'],gapk['160'],lh,displacement.max(),maxstep.max(),flush=True)
 if tag=='Y1':base=skin
 if tag in ['Y2','Y3']:assert np.max(abs(skin-base))<.003
out['ref']=refs
Path('Audit/shape5311.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':')),'utf8')
