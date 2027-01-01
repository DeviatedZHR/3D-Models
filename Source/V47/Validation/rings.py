"""Measure joint material loops through the lower, centre and upper ring at every frame.
Each panel projects a deformed loop to its own area normal, centred at the mean.
"""
from motion import *
def joints():
    data=np.load(Q/'Anatomy/rings.npz')
    q,_,ranges=surfaces(Q/'Anatomy')
    out={}
    for key,b in [('arm0',39),('arm1',66),('leg0',103),('leg1',111)]:
        ids=data[key]
        ctr=q[0][ids].mean(1)
        j=np.argmin(np.linalg.norm(ctr-pivot[b]*1000,axis=1))
        out[key]=ids[j]
    return q,ranges,out
def local(x):
    c=x-x.mean(1,keepdims=True)
    N=np.cross(c,np.roll(c,-1,axis=1)).sum(1)
    A=np.linalg.norm(N,axis=1)
    assert A.min()>0
    n=N/A[:,None]
    a=c[:,0]
    u=a-(a*n).sum(1)[:,None]*n
    u/=np.linalg.norm(u,axis=1,keepdims=True)
    B=np.stack([u,np.cross(n,u)],axis=1)
    return c@B.transpose(0,2,1),.5*A
def evaluate(key,q,ranges,loop):
    ids=np.concatenate([j for j in loop.values()])
    path,a=read_anim(key)
    m=matrices(a)
    root=Q/'Anatomy'
    d=deltas(root,key,ranges,len(m))
    mapping=np.full(len(q[0]),-1)
    mapping[ids]=np.arange(len(ids))
    j,v=d['body']
    selected=mapping[j]>=0
    delta=v[:,selected].astype('d')*1000
    idx=mapping[j[selected]]
    new=np.asarray([skin(q[0][ids],q[1][ids],q[2][ids],M)for M in m])
    after=new.copy()
    after[:,idx]+=delta
    p=Path(P/'Results'/'Rings')
    p.mkdir(exist_ok=True,parents=True)
    offset=0
    data={}
    for tag,h in loop.items():
        end=offset+len(h)
        ref,area=local(q[0][h][None])
        before,b=local(new[:,offset:end])
        done,f=local(after[:,offset:end])
        trace=np.stack([before,done],axis=1)
        assert abs(trace).max()<300
        data[tag]=np.rint(trace*100).astype('<i2')
        data[tag+'_areas']=np.stack([b,f],axis=1)/area
        data[tag+'_rest']=np.rint(ref*100).astype('<i2')
        data[tag+'_restArea']=area
        offset=end
    source={k:sha(root/(k+'.npz'))for k in ['body','rings']}
    source.update(delta=sha(root/'Delta'/(key+'.npz')),motion=sha(path))
    np.savez_compressed(p/(key+'.npz'),**data,source=json.dumps(source))
    print(key,len(a),[round(data[t+'_areas'][:,1].min(),3)for t in loop],flush=True)
if __name__=='__main__':
    q,ranges,loop=joints()
    keys=sys.argv[1:]
    for key in clips():
        if 'main'in keys and key!='pivot' or key in keys:evaluate(key,q,ranges,loop)

