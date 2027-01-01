"""Independent orthographic depth compositing, with no texture or decal assumptions."""
from groups import *
from geometry import skin
from numba import njit
from concurrent.futures import ThreadPoolExecutor
from math import ceil,floor
from time import perf_counter
angles=[(0,0),(0,35),(0,-25),(45,15),(-45,15),(90,0),(180,0),(-140,-20)]
labels=['all850','white850','main850','shown850','upper850','whiteUpper850','mainUpper850','shownUpper850','allSupport','backgroundWithinSupport','shownSupport','whiteArea','whiteVisibleArea','supportClippedVertices','shown850NoShell','shown850WithShell']
W,H,step=384,416,3.
@njit(cache=True,nogil=True)
def raster(v,t,slot,origin,views,w,h,spacing,supportFirst,show):
    proj=np.empty((len(v),3),np.float64)
    depth=np.empty((h,w,6),np.float32)
    out=np.zeros((len(views),16),np.int64)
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
            if i>=supportFirst and (u<0 or u>=w or b<0 or b>=h):out[k,13]+=1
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
                body=e[4]
                rest=max(e[0],shorts,main)
                visible=max(rest,body if show else -1.e6)
                if shorts>-1.e5:
                    out[k,0]+=1
                    out[k,1]+=int(white>shorts+.1)
                    out[k,2]+=int(main>shorts+.1)
                    out[k,3]+=int(visible<=shorts+.1)
                    out[k,14]+=int(rest<=shorts+.1)
                    out[k,15]+=int(max(rest,body)<=shorts+.1)
                    if e[5]>=shorts:
                        out[k,4]+=1
                        out[k,5]+=int(white>shorts+.1)
                        out[k,6]+=int(main>shorts+.1)
                        out[k,7]+=int(visible<=shorts+.1)
                if body>-1.e5:
                    out[k,8]+=1
                    out[k,9]+=int(rest< -1.e5)
                    out[k,10]+=int(body>rest+.1)
                if white>-1.e5:
                    out[k,11]+=1
                    out[k,12]+=int(white>=visible-.1)
    return out
def support():
    data=dict(np.load(Q/'Body'/'support.npz'))
    blob=gzip.decompress((site/'support.gz').read_bytes())
    sig,n,f,bones=np.frombuffer(blob,'<u4',4)
    assert sig==0x3653464b and bones==156
    at=16
    for k,t,c in [('pos','<f4',3*n),('faces','<u4',3*f),('ids','u1',4*n),('weights','<f4',4*n),('region','u1',n)]:
        a=np.frombuffer(blob,t,int(c),at)
        assert np.array_equal(data[k].ravel(),a),k
        at+=a.nbytes
    assert at==len(blob)
    p=np.ascontiguousarray(data['pos'],dtype='d')*1000
    return p,np.ascontiguousarray(data['ids']),np.ascontiguousarray(data['weights'],dtype='d'),np.ascontiguousarray(data['faces'])
def build(z,s):
    t=z['collision'][0]
    material=z['obj'][t[:,0]]
    slot=np.zeros(len(t),'i')
    slot[material==850]=1
    ids=np.flatnonzero(material==850)
    a=z['p'][t[ids]].mean(1)
    slot[ids[(a[:,1]<=-20)&(a[:,2]>=845)]]=5
    slot[material==946]=2
    slot[np.isin(material,[940,944])]=3
    return np.vstack((t,s[3]+len(z['p']))),np.r_[slot,np.full(len(s[3]),4,'i')]
def cameras(c):
    a=np.fromfile(path(c)/(c['id']+'.bin'),'<f4').reshape(-1,156,7).astype('d')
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
def measure(c,mode,z,s,tri,slot,workers):
    now=perf_counter()
    select(c,mode)
    m=model.matrices(c,z)
    values=model.decoded(c) if mode!='raw' else {}
    origin,view=cameras(c)
    def frame(i):
        v=skin(z['p'],z['ids'],z['w'],m[i])
        model.apply(v,values.get(i,[]))
        body=skin(s[0],s[1],s[2],m[i])
        x=np.vstack((v,body))
        return raster(x,tri,slot,origin[i],view[i],W,H,step,len(v),mode!='V45')
    out=P/mode
    out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=workers)as pool:
        results=np.array([frame(0),*pool.map(frame,range(1,len(m)))])
    np.savez_compressed(out/(c['id']+'-projection.npz'),labels=np.array(labels),data=results,angles=angles,mm_per_pixel=step,support_hash=digest(Q/'Body'/'support.npz'))
    x=results[:,1].sum(0)
    print(c['id'],mode,len(results),round(perf_counter()-now,2),round(100*x[5]/x[4],2),round(100*x[1]/x[0],2),'clip',results[:,:,13].max(),flush=True)
if __name__=='__main__':
    mode=sys.argv[1];s=support();z=model.load();t,l=build(z,s)
    for c in items(mode,sys.argv[2:]):measure(c,mode,z,s,t,l,8)

