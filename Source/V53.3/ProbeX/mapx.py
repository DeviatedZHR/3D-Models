from pathlib import Path
import numpy as np,sys,hashlib,json,zipfile,struct,io
from scipy.spatial.transform import Rotation
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
R=Path(__file__).resolve().parent;V=R.parent
sys.path.insert(0,str(V.parent/'V52.9/Tools/ref529'));import pm
a=np.load(V.parent/'V52.9/Temp/ref/X.npz');x=np.load(V/'Temp/refsX.npz');s=np.load(V/'Temp/S1.npz');d=np.load(R/'j.npz')
path=next((Path.home()/'Downloads').glob('*终末地*小刻*茶叶味香皂*.zip'))
with zipfile.ZipFile(path)as zz:b=zz.read(next(u for u in zz.infolist()if pm.zn(u).endswith('.pmx')))
assert hashlib.sha256(b).hexdigest()==str(a['sha'])
src=io.BytesIO(b);src.seek(9);enc,ex,wv,t,m,bn,mm,rb=src.read(8)
def rd():return int.from_bytes(src.read(4),'little')
for _ in range(4):src.seek(rd(),1)
nv=rd();uv=np.zeros((nv,2),'f');norm=np.zeros((nv,3))
for i in range(nv):
 pts=struct.unpack('<8f',src.read(32));uv[i]=pts[6],1-pts[7];norm[i]=pts[3],pts[5],pts[4];src.seek(16*ex,1)
 typ=src.read(1)[0];src.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[typ]+4,1)
N=4777
assert (x['part'][:N]==9).all()
F=x['f'][x['part'][x['f'][:,0]]==9]
assert np.array_equal(F,a['f'][19114:26751][:,[0,2,1]])
J=x['joints'][0];B=s['joints'][0];D=B-J
p=x['v'][0,:N].astype(float);q=p.copy()
ms=s['ids'][s['part']]=='0972';v=s['v'][0,ms].astype(float)
sn=d['names'][np.argmax(d['weights'],1)]
xn=a['n'][a['ids'][:N][np.arange(N),a['ws'][:N].argmax(1)]]
def sm(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
u=np.abs(p[:,0]);z=p[:,2]
for sg,j,l,ch in [(1,15,'L','左'),(-1,6,'R','右')]:
 side=(sg*p[:,0]>0)
 arm=side*sm((u-24)/82)*sm((z-955)/100)*sm((1440-z)/55)
 q+=arm[:,None]*D[j]
 q+=((1-arm)*side*sm((1000-z)/90)*sm((z-155)/404)*sm((953-z)/394)*(u<200))[:,None]*D[j+5]
 for name,lab in zip(['Index','Middle','Ring','Pinky','Thumb'],'人中薬小親'):
  h=np.char.startswith(xn,ch+lab+'指')&(z<965)
  b1=np.char.startswith(sn,'DEF-Finger_'+name)&np.char.endswith(sn,'.'+l)
  b1&=v[:,2]<({'Thumb':952,'Pinky':929}.get(name,929))
  cloud=p[h];tgt=v[b1]
  def principal(m):
   w=np.linalg.svd(m-m.mean(0),full_matrices=False)[2][0];return w if w[2]<0 else -w
  ux=principal(cloud);us=principal(tgt)
  M=Rotation.align_vectors(us,ux)[0]
  base=M.apply(cloud-cloud.mean(0));tgt=tgt-tgt.mean(0)+v[b1].mean(0)
  center=tgt.mean(0)+us*((tgt-tgt.mean(0))@us).max()-us*(base@us).max()
  q[h]=base+center
  print(l,name,h.sum(),len(tgt),np.round(center,1))
use=(q[F,2].max(1)<=1430)
G=F[use];orig=G.copy()
# UV seam vertices in identical positions are welded for rim distance only.
_,ind,inv=np.unique(np.round(q,2),axis=0,return_index=True,return_inverse=True)
inv=inv.reshape(-1);f=inv[G]
E=np.sort(np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel())),axis=1)
E,c=np.unique(E,axis=0,return_counts=True);pts=q[ind]
g=coo_matrix((np.linalg.norm(pts[E[:,0]]-pts[E[:,1]],axis=1),E.T),shape=(len(ind),len(ind)))
rim=dijkstra(g,directed=False,indices=np.unique(E[c==1]),min_only=True)[inv]
print('raw faces',len(F),'body',len(G),'edge flags',(c==1).sum(),(c>2).sum())
# Complement only the uncovered lower right leg with the original left leg during transfer.
mir=((q[G,0].min(1)>0)&(q[G,2].max(1)<845)&(q[G,0].max(1)<200))
top=np.vstack([G,G[mir][:,[0,2,1]]+N])
np.savez(R/'raw.npz',q=q,G=G,F=F,uv=uv[:N],rim=rim,top=top,ws=a['ws'][:N],bones=a['ids'][:N],names=a['n'],rawsha=a['sha'],nvert=N,openedges=(c==1).sum())
