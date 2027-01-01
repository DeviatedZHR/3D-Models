"""V46 orthographic reference sampler extended to distinguish V47 skin and former shorts targets."""
from scan import *
from math import ceil,floor
from projection import angles,W,H,step
view_labels=['all850','white850','main850','shown850','upper850','whiteUpper850','mainUpper850','shownUpper850',
             'bodyROI','bodyBeforeShortsROI','bodyBeforeAllROI','whiteArea','whiteVisibleArea','clipped850Vertices',
             'shown850Under','bodyROIfront','target','whiteTarget','mainTarget','targetUpper','whiteTargetUpper','mainTargetUpper']
@njit(cache=True,nogil=True)
def raster(v,t,slot,origin,views,w,h,spacing,shortsFirst):
    proj=np.empty((len(v),3),np.float64)
    depth=np.empty((h,w,9),np.float32)
    out=np.zeros((len(views),22),np.int64)
    for k in range(len(views)):
        depth.fill(-1.e6)
        R=views[k]
        for i in range(len(v)):
            x,y,z=v[i,0]-origin[0],v[i,1]-origin[1],v[i,2]-origin[2]
            u=(R[0,0]*x+R[0,1]*y+R[0,2]*z)/spacing+.5*(w-1)
            b=(R[1,0]*x+R[1,1]*y+R[1,2]*z)/spacing+.5*(h-1)
            proj[i,0]=u
            proj[i,1]=b
            proj[i,2]=R[2,0]*x+R[2,1]*y+R[2,2]*z
            if i>=shortsFirst and (u<0 or u>=w or b<0 or b>=h):out[k,13]+=1
        for i in range(len(t)):
            a,b,c=t[i,0],t[i,1],t[i,2]
            ax,ay,az=proj[a,0],proj[a,1],proj[a,2]
            bx,by,bz=proj[b,0],proj[b,1],proj[b,2]
            cx,cy,cz=proj[c,0],proj[c,1],proj[c,2]
            xmin=max(0,ceil(min(ax,bx,cx)));xmax=min(w-1,floor(max(ax,bx,cx)))
            if xmin>xmax:continue
            ymin=max(0,ceil(min(ay,by,cy)));ymax=min(h-1,floor(max(ay,by,cy)))
            if ymin>ymax:continue
            dx,dy=bx-ax,by-ay
            ex,ey=cx-ax,cy-ay
            det=dx*ey-dy*ex
            if abs(det)<1.e-10:continue
            a1,b1,a2,b2=ey/det,-ex/det,-dy/det,dx/det
            mat=slot[i]
            for y in range(ymin,ymax+1):
                da=b1*(y-ay)
                db=b2*(y-ay)
                for x in range(xmin,xmax+1):
                    p=a1*(x-ax)+da
                    if p<0 or p>1:continue
                    q=a2*(x-ax)+db
                    if q<0 or p+q>1:continue
                    z=az+p*(bz-az)+q*(cz-az)
                    if z>depth[y,x,mat]:depth[y,x,mat]=z
        for y in range(h):
            for x in range(w):
                e=depth[y,x]
                shorts=max(e[1],e[5])
                white=e[2]
                main=max(white,e[3])
                body=max(e[4],e[8])
                visible=max(e[0],shorts,main,body)
                if shorts>-1.e5:
                    out[k,0]+=1
                    out[k,1]+=int(white>shorts+.1)
                    out[k,2]+=int(main>shorts+.1)
                    out[k,3]+=int(visible<=shorts+.1)
                    out[k,14]+=int(body<=shorts+.1)
                    if e[5]>=shorts:
                        out[k,4]+=1
                        out[k,5]+=int(white>shorts+.1)
                        out[k,6]+=int(main>shorts+.1)
                        out[k,7]+=int(visible<=shorts+.1)
                if e[8]>-1.e5:
                    out[k,8]+=1
                    if e[8]>=body:
                        out[k,15]+=1
                        if e[8]>shorts+.1:
                            out[k,9]+=1
                            out[k,10]+=int(e[8]>=visible-.1)
                if white>-1.e5:
                    out[k,11]+=1
                    out[k,12]+=int(white>=visible-.1)
                ref=max(e[6],e[7])
                if ref>-1.e5:
                    out[k,16]+=1
                    out[k,17]+=int(white>ref+.1)
                    out[k,18]+=int(main>ref+.1)
                    if e[7]>=ref:
                        out[k,19]+=1
                        out[k,20]+=int(white>ref+.1)
                        out[k,21]+=int(main>ref+.1)
    return out
def cameras(anim):
    a=anim.astype('d')
    hip=(a[:,101,4:]+a[:,109,4:])*500
    R=a[:,101,4:]-a[:,109,4:];R[:,2]=0
    R/=np.linalg.norm(R,axis=1,keepdims=True)
    Z=np.tile([0.,0.,1.],(len(a),1))
    F=np.cross(R,Z)
    mats=[]
    for yaw,pitch in angles:
        cs,sn=np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
        cp,sp=np.cos(np.radians(pitch)),np.sin(np.radians(pitch))
        D=cs*F+sn*R
        mats.append(np.stack((cs*R-sn*F,cp*Z-sp*D,sp*Z+cp*D),axis=1))
    return hip+[0.,0.,170.],np.stack(mats,axis=1)
def build_views(v,t,objs,ref,first,start):
    m=np.zeros(len(t),'i')
    m[objs==946]=2
    m[np.isin(objs,[940,944])]=3
    ids=np.flatnonzero(objs==850)
    def upper(tris):
        a=v[tris].mean(1)
        return (a[:,1]<=-20)&(a[:,2]>=845)
    m[ids]=np.where(upper(t[ids]),5,1)
    m[(t[:,0]>=first)&(t[:,0]<start)]=4
    # Internal body patch restricted to the central area sampled by the newly tailored shorts.
    # Exclude leg and waist cuffs by peeling two complete topological rings.
    pack=np.load(Q/'Anatomy/shorts.npz')
    inside=np.zeros(len(v),bool)
    if 'anchor' in pack:
        inside[pack['anchor']+first]=True
        tri=t[m==4]
        for _ in range(2):inside[tri[~inside[tri].all(1)].ravel()]=False
        m[inside[t].all(1)]=8
    assert (m==8).sum()>0
    return np.ascontiguousarray(np.vstack((t,ref)),'i'),np.ascontiguousarray(np.r_[m,np.where(upper(ref),7,6)],'i')

