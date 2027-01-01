"""Neutral long-stockings / boot adaptation, preserving S1 sole height and indices."""
from kit535 import *
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter,map_coordinates

def circles(points,faces,z,dirs):
    """Sample convex support and bisected centers of horizontal mesh slices."""
    F0=faces[(points[faces,0]>0).all(1)&(points[faces,2].min(1)<z[-1]+2)]
    e=edges(F0)
    a,b=points[e].transpose(1,0,2)
    c=[];r=[]
    for h in z:
        mask=(a[:,2]<h)!=(b[:,2]<h)
        A=a[mask];d=b[mask]-A
        t=A[:,:2]+d[:,:2]*((h-A[:,2])/d[:,2])[:,None]
        x=(t.max(0)+t.min(0))/2
        eq=ConvexHull(t-x).equations
        c.append(x)
        r.append((-eq[:,2]/np.maximum(dirs@eq[:,:2].T,1e-9)).min(1))
    c=gaussian_filter(np.array(c),[3,0],mode='nearest')
    r=gaussian_filter(np.array(r),[3.,2.8],mode=('nearest','wrap'))
    return c,r
def build(p):
    D=np.zeros_like(v)
    # Move coincident shoe and stocking points by the same amount at the ankle.
    # The outsole, welt, and lowest sole contact height stay fixed.
    valid=select(sock+' '+shoe)
    w=v[valid]
    x,y,z=w.T
    sign=np.sign(x)
    g=lambda u:np.exp(-u*u)
    amp=ramp(z,36.2,52)*(1-ramp(z,109,152))
    dx=sign*np.tanh((np.abs(x)-76)/19.)*(.76+2.55*g((y+47)/36)+.76*g((y-29)/21))
    dy=1.8*ramp(y,22,65)-.6*ramp(-y,100,170)
    dz=1.3*g((y+126)/39)*ramp(z,37,59)+.8*g((y+59)/26)*ramp(z,54,85)
    D[valid]=np.c_[dx,dy,dz]*amp[:,None]
    D[valid,0]-=sign*2.95*ramp(z,36.2,41.3)*g((abs(x)-48)/10.5)*g((y+60)/19)*g((z-42)/10)
    # Retain original roll, seam and embossed motifs. Freeze the reference
    # outside radius at the last complete section below the folded upper lip.
    z0=np.arange(112.,475.,2.)
    z1=np.arange(112.,516.,2.)
    n=144
    theta=np.arange(n)*2*np.pi/n
    unitvec=np.column_stack([np.sin(theta),-np.cos(theta)])
    old,ro=circles(v,F[fl=='0959'],z0,unitvec)
    new,rn=circles(p,T,z1,unitvec)
    sel=select(sock)
    x,y,h=v[sel].T
    sign=np.sign(x)
    def ctr(z,v):return np.column_stack([np.interp(h,z,c) for c in v.T])
    u=ctr(z0,old);q=ctr(z1,new)
    vec=np.c_[abs(x),y]-u
    radial=unit(vec)
    az=np.arctan2(vec[:,0],-vec[:,1])/(2*np.pi)*n
    def lut(r):return map_coordinates(r,[np.clip((h-112)/2,0,len(r)-1),az],mode='grid-wrap',order=1)
    ease=np.interp(h,[110,165,225,325,395,429,457,478,500],[3.3,3.1,3.1,3.9,3.9,3.5,3.5,4.6,5.3])
    # The S1 return lip folds towards the knee in back; keep the fold relative
    # to the shell and sweep its inner edge clear of the popliteal skin.
    ease+=6.2*ramp(h,460,493)*np.maximum(0.,radial[:,1])**4
    ease+=1.45*g((h-389)/62)*ramp(radial[:,0],.1,.76)
    off=q-u+radial*(lut(rn)-lut(ro)+ease)[:,None]
    D[sel,:2]+=off*np.c_[sign,np.ones(len(h))]*ramp(h,130,183)[:,None]
    # Project each of the three independent ornaments onto its local rigid fit.
    # No stretch or shear of the star points is introduced by the soft sock field.
    for ornament in [(lab=='0965')&(v[:,1]<30),(lab=='0965')&(v[:,1]>30),lab=='0966']:
        o=v[ornament]
        dst=o+D[ornament]
        x=o-o.mean(0)
        y=dst-dst.mean(0)
        l,_,r=np.linalg.svd(x.T@y)
        if np.linalg.det(l@r)<0:l[:,-1]*=-1
        D[ornament]=x@(l@r)+dst.mean(0)-o
    assert (D[~valid]==0).all()
    assert (D[select('0962 0964')]==0).all()
    return D
if __name__=='__main__':
    d=build(body())
    np.save(U/'socks.npy',d)
    for label in (sock+' '+shoe).split():print(label,np.round(np.percentile(lens(d[lab==label]),[0,50,95,100]),2))

