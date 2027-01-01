"""V52. Tailored surface facings, all distances in physical millimetres until export.
Only user-provided model meshes are read. No textures or image edits.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter1d
D=Path(__file__).resolve().parent
R=D.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
draft='--draft' in sys.argv
path=R/('V51.2/Temp/fit-E2.npz' if draft else 'V52/Fit/fit-V52.npz')
prefix='draft' if draft else 'trims'
with np.load(path) as ar:P={int(k[-4:]):ar[k].astype(float)*1000 for k in ar.files}
with np.load(R/'V51.1/Temp/tri.npz') as ar:F={int(k):ar[k]for k in ar.files if k.isnumeric()}
surf={i:P[i][F[i]]for i in [940,946]}
data={};report={'source':str(path.relative_to(R)),'sha256':sha(path),'panels':{}}
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def radial(deg):
    a=np.deg2rad(deg)
    return np.stack([np.sin(a),-np.cos(a),np.zeros_like(a)],axis=-1)
def horiz(i,z):
    p=surf[i]
    t=p[:,:,2]-z
    a,b=t,np.roll(t,1,axis=1)
    mask=(a<=0)!=(b<=0)
    u,v=p[mask],np.roll(p,1,axis=1)[mask]
    return u+(a[mask]/(a[mask]-b[mask]))[:,None]*(v-u)
def bottom(i,deg):
    # Intersect the radial plane with all mesh edges. Pick the hem, not the upper shoulder opening.
    p=surf[i]
    d=radial(deg)
    a=d[1]*p[:,:,0]-d[0]*p[:,:,1];b=np.roll(a,1,axis=1)
    mask=(a<=0)!=(b<=0)
    u,v=p[mask],np.roll(p,1,axis=1)[mask]
    hits=u+(a[mask]/(a[mask]-b[mask]))[:,None]*(v-u)
    hits=hits[hits@d>0]
    z0=hits[:,2].min()
    # Folded inner layer has several return lips on a common radial plane.
    if i==946:
        near=hits[hits[:,2]<z0+14];z0=near[near@d>np.max(near@d)-4,2].min()
    return z0
def project(i,dist,heights,dirs):
    # Per-column projection along front or local radial direction onto actual triangles.
    Q=surf[i];Z=Q[:,:,2];low=Z.min(1);high=Z.max(1)
    sizes=dist.shape
    ids=np.empty(sizes+(4,),float)
    points=np.empty(sizes+(3,),float)
    for row,(xs,zs,d) in enumerate(zip(dist,heights,dirs)):
        u=np.array([-d[1],d[0],0.])
        cand=np.flatnonzero((low<=zs.max()+1e-8)&(high>=zs.min()-1e-8))
        q=Q[cand];sx=q@u
        ok=(sx.min(1)<=xs.max()+1e-8)&(sx.max(1)>=xs.min()-1.e-8)
        cand=cand[ok];q=q[ok];sx=sx[ok]
        x0,x1,x2=sx.T
        z0,z1,z2=q[:,:,2].T
        k=(x0-x2)*(z1-z2)-(z0-z2)*(x1-x2)
        mask=np.abs(k)>1e-9
        k[~mask]=1
        a=((xs[:,None]-x2)*(z1-z2)-(zs[:,None]-z2)*(x1-x2))/k
        b=((zs[:,None]-z2)*(x0-x2)-(xs[:,None]-x2)*(z0-z2))/k
        bary=np.stack([a,b,1-a-b],axis=2)
        r=np.sum(bary*(q@d)[None,:,:],axis=2)
        r[(bary.min(2)<-1e-6)|~mask[None,:]]=-1e8
        j=np.argmax(r,axis=1);k=np.arange(len(xs));best=r[k,j]
        if np.min(best)<20:raise ValueError((i,row,xs,zs,d,best))
        weight=bary[k,j];ids[row]=np.column_stack([cand[j],weight])
        points[row]=np.sum(weight[:,:,None]*q[j],axis=1)
    return points,ids
def patch(tag,i,dist,heights,dirs,line,materials):
    # Reserve a 0.7 mm rounded thread channel in the inset tape before projection.
    def insert_column(x):
        r=x[:,5]-x[:,4];c=.5*(x[:,5]+x[:,4])
        return np.column_stack((x[:,:5],c-.165*r,c+.165*r,x[:,5:]))
    dist=insert_column(dist);heights=insert_column(heights)
    line=line[:5]+[line[4]+.16,line[5]+.16]+line[5:]
    materials=materials[:5]+[materials[4]]*2+materials[5:]
    foot,bary=project(i,dist,heights,dirs)
    shift=np.asarray(line)[None,:,None]
    point=foot+dirs[:,None,:]*shift
    m,n=dist.shape
    grid=np.arange(m*n).reshape(m,n)
    v=grid[:-1,:-1]
    faces=np.stack((v,v+1,v+n+1,v+n),axis=2)
    tro=np.cross(point[:-1,1:]-point[:-1,:-1],point[1:,:-1]-point[:-1,:-1])
    if np.median(np.sum(tro*dirs[:-1,None,:],axis=2))<0:
        faces=faces[:,:,[0,3,2,1]]
    ribbon=np.linalg.norm(np.diff(foot[:,n//2],axis=0),axis=1)
    length=np.r_[0,ribbon.cumsum()];width=np.linalg.norm(np.diff(foot,axis=1),axis=2).sum(1)
    uv=np.zeros((m,n,2));uv[:,:,0]=np.linspace(0,1,n)[None,:];uv[:,:,1]=length[:,None]/max(length[-1],1.)
    mat=np.tile(np.asarray(materials,'i'),(m-1,1))
    # Inlaid alternating silver running stitches, grouped into repeating bars.
    mat[((length[1:]+length[:-1])*.5 % 7.3)<3.9,5]=2 if i==940 else 6
    assert mat.shape==(m-1,n-1)
    save(tag,i,point.reshape(-1,3),faces.reshape(-1,4),mat.ravel(),uv.reshape(-1,2),bary.reshape(-1,4))
    report['panels'][tag].update(length_mm=float(length[-1]),width_mm=np.round(np.percentile(width,[0,50,100]),2).tolist(),step_mm=float(ribbon.max()))
    return point,dirs,bary,length
def save(tag,i,pts,faces,mat,uv,target):
    assert len(uv)==len(pts)==len(target) and len(mat)==len(faces) and len(faces)>0
    assert np.isfinite(pts).all() and np.isfinite(uv).all() and np.isfinite(target).all()
    assert target[:,0].max()<len(F[i]) and target[:,0].min()>=0
    assert target[:,1:].min()>-1e-5 and np.allclose(target[:,1:].sum(1),1)
    support=(surf[i][target[:,0].astype(int)]*target[:,1:,None]).sum(1)
    offset=np.linalg.norm(pts-support,axis=1)
    data[tag+'_p']=(pts*.001).astype('<f4')
    data[tag+'_f']=faces.astype('<i4')
    data[tag+'_m']=mat.astype('<i4')
    data[tag+'_uv']=uv.astype('<f4')
    data[tag+'_target']=target.astype(float)
    data[tag+'_source']=np.array(i,int)
    report['panels'][tag]=dict(source=i,vertices=len(pts),polygons=len(faces),support_offset_mm=np.round(np.percentile(offset,[0,50,100]),3).tolist())
def band(tag,i,start,end,style=1):
    a=np.linspace(start,end,int(abs(end-start)*2)+1)
    bottomz=gaussian_filter1d(np.array([bottom(i,d) for d in a]),.8,mode='nearest')
    s=np.linspace(0,1,len(a))
    taper=np.minimum(1,np.minimum(s,1-s)*22)
    d=radial(a);vx=np.array([-4.5,-4.1,-3.3,-2.5,-1.1,1.1,2.6,3.6,4.1,4.5])
    if i==946:vx*=.84
    z=bottomz[:,None]+(8.7 if i==946 else 9.7)+(taper[:,None]*.75+.25)*vx[None,:]
    line=[.42,.94,1.11,1.16,1.22,1.22,1.12,1.13,.94,.42]
    materials=[6,2,3,0,0,0,5,2,6] if style else [6,2,5,3,3,3,5,2,6]
    p,dirs,bt,l=patch(tag,i,z*0,z,d,line,materials)
    print(tag,round(l[-1],2),np.round([bottomz.min(),bottomz.max()]),np.round(np.max(abs(np.diff(bottomz))),2))
def facing(side,tag,zend):
    p=P[940];mask=(p[:,0]*side>0)&(p[:,1]<-40)
    z0=np.min(p[mask,2]);z=np.linspace(z0+24,zend,int((zend-z0-24)/2)+1)
    xs=[]
    for h in z:
        a=horiz(940,h)
        a=a[(a[:,0]*side>1)&(a[:,1]<-45)]
        xs.append(np.min(a[:,0]*side))
    s=np.linspace(0,1,len(z));t=np.minimum(1,np.minimum(s,1-s)*22)
    v=np.array([-3.9,-3.5,-2.9,-2.1,-.9,.9,2.0,2.9,3.5,3.9])
    x=side*(gaussian_filter1d(np.asarray(xs),.7,mode='nearest')[:,None]+9.2+(.25+.75*t[:,None])*v[None,:])
    d=np.broadcast_to([0.,-1.,0.],(len(z),3))
    line=[.51,.99,1.36,1.59,1.69,1.69,1.59,1.34,.99,.51]
    m=[6,2,3,0,0,0,5,2,6]
    patch(tag,940,x,z[:,None]+x*0,d,line,m)
def star(tag,side,facing,rim):
    # Stamped silver four-point terminal with a small split-tone metal centre.
    a=data[facing+'_p'].astype(float)*1000
    b=data[rim+'_p'].astype(float)*1000
    b=b[-1] if side<0 else b[0]
    z=a[0,2]-(9 if side<0 else 7.6)
    e=horiz(940,z);e=e[(e[:,0]*side>1)&(e[:,1]<-45)]
    x=side*(np.min(e[:,0]*side)+(14.7 if side<0 else 18.3))
    dx=np.array([6.2,1.8,0,-1.8,-6.2,-1.8,0,1.8])
    dz=np.array([0,2.1,7.65,2.1,0,-2.1,-7.65,-2.1])
    r=np.array([1.,.84,.52,.25])[:,None]
    vx=x+r*dx;vz=z+r*dz
    pts,links=project(940,vx,vz,np.tile([0.,-1.,0.],(len(r),1)))
    lift=np.asarray([.65,1.6,2.55,2.98])[:,None]
    pts[:,:,1]-=lift
    centre,link=project(940,np.array([[x]]),np.array([[z]]),np.array([[0.,-1.,0.]]))
    centre[0,0,1]-=3.65
    coords=np.vstack([pts.reshape(-1,3),centre[0]])
    uv=(coords[:,[0,2]]-[x,z])/[14.,17.]+.5
    links=np.vstack([links.reshape(-1,4),link[0]])
    faces=[];mats=[]
    for row in range(3):
        for j in range(8):
            left=row*8+j;right=row*8+(j+1)%8
            faces.extend([[left,right,left+8],[left+8,right,right+8]])
            mats.extend([([6,2,2] if j%2 else [2,3,5])[row]]*2)
    for j in range(8):
        faces.append([24+j,24+(j+1)%8,32]);mats.append(1)
    save(tag,940,coords,np.asarray(faces),np.asarray(mats),uv,links)

if __name__=='__main__':
    facing(-1,'Facing_A',1168)
    facing(1,'Facing_B',1115)
    band('CoatFront_A',940,-79,-43)
    band('CoatFront_B',940,53,78)
    band('CoatRear_A',940,-163,-100)
    band('CoatRear_B',940,101,170)
    band('DressArc',946,-33,24,0)
    star('Point_A',-1,'Facing_A','CoatFront_A')
    star('Point_B',1,'Facing_B','CoatFront_B')
    np.savez_compressed(D/(prefix+'.npz'),**data)
    (D/(prefix+'.json')).write_text(json.dumps(report,indent=2),'utf8')

