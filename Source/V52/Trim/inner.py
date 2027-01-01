"""E2 layered tailoring. Wrap the lining and skirt independently, with original surface support."""
import sys
sys.dont_write_bytecode=True
from tailoring import D,F,P,surf,path,sha,project,save,report,data
import numpy as np,json
surf[975]=P[975][F[975]]
def draw(tag,i,x,z,lift,mat):
    m,n=x.shape
    direction=np.tile([0.,-1.,0.],(m,1))
    foot,links=project(i,x,z,direction)
    # Arc-length parameter along the actual cotton or satin panel.
    q=foot+direction[:,None,:]*np.asarray(lift)[None,:,None]
    gap=np.linalg.norm(np.diff(foot[:,n//2],axis=0),axis=1)
    dist=np.r_[0,gap.cumsum()]
    u=np.zeros((m,n,2));u[:,:,0]=np.linspace(0,1,n)[None,:];u[:,:,1]=dist[:,None]/dist[-1]
    idx=np.arange(m*n).reshape(m,n)[:-1,:-1]
    f=np.stack([idx,idx+1,idx+n+1,idx+n],axis=2)
    s=np.cross(q[:-1,1:]-q[:-1,:-1],q[1:,:-1]-q[:-1,:-1])
    if np.median(s[:,:,1])>0:f=f[:,:,[0,3,2,1]]
    colors=np.tile(np.asarray(mat),(m-1,1))
    save(tag,i,q.reshape(-1,3),f.reshape(-1,4),colors.ravel(),u.reshape(-1,2),links.reshape(-1,4))
    w=np.linalg.norm(np.diff(foot,axis=1),axis=2).sum(1)
    report['panels'][tag].update(length_mm=float(dist[-1]),width_mm=np.round(np.percentile(w,[0,50,100]),3).tolist(),step_mm=float(gap.max()))
def waist():
    s=np.linspace(-1,1,75)[:,None]
    t=np.array([-1.,-.92,-.76,-.69,-.45,0,.45,.69,.76,.92,1.])[None,:]
    x=-1.5+s*46.+.58*t*s
    z=1124.+14.*(np.sqrt(s*s+.014)-np.sqrt(.014))+t*(6.45-2.1*s*s)
    draw('DressWaist',946,x,z,[.38,.63,.83,.69,.91,1.08,.91,.69,.83,.63,.38],[6,2,5,3,3,3,3,5,2,6])
def darts(side,label):
    s=np.linspace(0.,1.,152)[:,None]
    t=np.array([-1.,-.74,-.47,0.,.47,.74,1.])[None,:]
    width=1.95*(.27+.73*np.minimum(1,np.minimum(s,1-s)*21))
    x=side*(19.+29.*(1-s)**1.39)+width*t
    z=807.+310.*s+.38*side*t
    draw('DressDart_'+label,946,x,z,[.33,.56,.87,1.04,.87,.56,.33],[5,2,3,3,2,5])
def ribs(side,label):
    for index in range(3):
        s=np.linspace(0,1,51)[:,None];t=np.array([-1.,-.61,0.,.61,1.])[None,:]
        x=side*(14.+6.5*index+4.4*(s-.49)**2)+1.28*t
        z=1034.+7.*index+s*161.+t*0.
        draw('LiningRib_'+label+str(index+1),975,x,z,[.28,.54,.71,.54,.28],[6,3,3,6])
if __name__=='__main__':
    waist()
    for side,label in [(-1,'A'),(1,'B')]:
        darts(side,label);ribs(side,label)
    np.savez_compressed(D/'inner.npz',**data)
    (D/'inner.json').write_text(json.dumps(report,indent=2),'utf8')
    print('Fit',report['sha256'],'Seal',sha(D/'inner.npz'),sum(len(data[k]) for k in data if k.endswith('_p')))

