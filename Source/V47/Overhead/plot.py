from pathlib import Path
import sys,os,numpy as np,io,base64
P=Path(__file__).resolve().parent;Q=P.parent;S=Q/'Scratch/Overhead'
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(S/'cache')
sys.path.insert(0,str(Q/'Validation'))
import layers,scan,motion
from numba import njit
from PIL import Image

@njit(cache=True,nogil=True)
def render(v,t,tag,C,R,size,colors):
    uv=np.empty_like(v)
    origin=.5*(size-1)
    out=np.full((2*size,size,3),244,np.uint8)
    depth=np.full((2*size,size),-1.e6)
    for j in range(len(v)):
        for l in range(3):
            val=0.
            for i in range(3):
                val+=(v[j,i]-C[i])*R[l,i]
            uv[j,l]=val if l==2 else origin+val*size/1310.
    for i in range(len(t)):
        a,b,c=t[i]
        ax,ay,az=uv[a];bx,by,bz=uv[b];cx,cy,cz=uv[c]
        lo=max(0,int(np.ceil(min(ax,bx,cx))));hi=min(size-1,int(np.floor(max(ax,bx,cx))))
        if lo>hi:continue
        bottom=max(0,int(np.ceil(min(ay,by,cy))));top=min(size-1,int(np.floor(max(ay,by,cy))))
        if bottom>top:continue
        dx,dy,dz=bx-ax,by-ay,bz-az
        ex,ey,ez=cx-ax,cy-ay,cz-az
        det=dx*ey-dy*ex
        if abs(det)<1.e-10:continue
        nx=dy*ez-dz*ey;ny=dz*ex-dx*ez
        sign=-1. if det<0 else 1.
        lit=sign*(-.32*nx-.51*ny+.8*det)/np.sqrt(nx*nx+ny*ny+det*det)
        k=tag[i]
        r,g,b0=colors[k]*(.62+.40*max(0.,lit))
        for y in range(bottom,top+1):
            for x in range(lo,hi+1):
                u=((x-ax)*ey-(y-ay)*ex)/det
                if u<0 or u>1:continue
                w=((y-ay)*dx-(x-ax)*dy)/det
                if w<0 or w+u>1:continue
                z=az+u*dz+w*ez
                for n in range(0 if k<=2 else 1,2):
                    o=y+n*size
                    if z>depth[o,x]:
                        depth[o,x]=z
                        out[o,x,0]=r;out[o,x,1]=g;out[o,x,2]=b0
    return out


q=scan.surfaces(Q/'Anatomy')[0];z=motion.model.load()
old=z['collision'][0]
ids=z['obj'][old[:,0]]
keep=~np.isin(ids,motion.removed)
T=np.vstack((old[keep],q[3]+len(z['p']))).astype('i')
names=np.r_[ids[keep],layers.make_tags(z,q)]
tags=np.full(len(T),8,'i')
tags[np.isin(names,[1559,1800,1849])]=0
tags[np.isin(names,[844,848])]=1
tags[names==849]=2
tags[names==850]=3
tags[np.isin(names,[940,944])]=4
tags[np.isin(names,[938,939,941,942])]=5
tags[names==946]=6
tags[np.isin(names,[951,952,953])]=7
colors=np.array([[94,174,160],[254,157,84],[65,176,166],[95,73,134],[62,111,177],[83,143,218],[234,245,249],[223,168,79],[152,173,190]],'d')
R=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,-1.,0.]])
size=470; C=np.array([0.,-24.,1240.])
imgs={}
for i in [28,0,9,16,21,37,46,56]:
 rows=[]
 for mode in [0,1]:
  x=np.load(S/f'{mode}_{i}.npy')
  all=render(x,T,tags,C,R,size,colors)
  t=tags<=3
  part=render(x,T[t],tags[t],C,R,size,colors)
  rows.append(np.hstack((part[:size],part[size:],all[size:])))
 buf=io.BytesIO();Image.fromarray(np.vstack(rows)).save(buf,'WebP',quality=93)
 imgs[i+1]=base64.b64encode(buf.getvalue()).decode('ascii')
import json
(S/'imgs.json').write_text(json.dumps(imgs),'utf8')

