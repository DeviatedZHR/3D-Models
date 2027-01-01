"""Signed swept volumes between bare LBS and corrected body, in litres."""
from scan import *
def change(x,y,face,region):
    def normal(p):
        a,b,c=p[face].transpose(1,0,2)
        return np.cross(b-a,c-a)
    # Integrated flux of current displacement, quadratic in interpolation t.
    n=(normal(x)+4.*normal(.5*(x+y))+normal(y))/6e6
    flux=np.einsum('ijk,ik->ij',(y-x)[face],n)/6
    out=np.bincount(region[face].ravel(),weights=flux.ravel(),minlength=16)
    delta=(np.sum(normal(y)*y[face[:,0]])-np.sum(normal(x)*x[face[:,0]]))/6e6
    assert abs(out.sum()-delta)<1.e-6
    return out
if __name__=='__main__':
    root=Q/'Anatomy'
    q,_,rg=surfaces(root)
    s=read_surface(root/'body.npz','body')
    for k,j in (('seat',106),('seat',64),('squat',32),('reach',57)):
        f=j-1
        path,anim=read_anim(k)
        m=matrices(anim)
        d=deltas(root,k,rg,len(m))
        v=skin(q[0],q[1],q[2],m[f])
        x=shape(v.copy(),d,f)
        n=len(s[0])
        b=change(v[:n],x[:n],s[3],s[4])
        print(k,j,round(sum(b),3),dict(zip(reg[1:],b[1:].round(3).tolist())))

