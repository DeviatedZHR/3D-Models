"""Estimate palm and finger embedment against the intact lower body, avoiding the former open thigh crop.
Temporary, read-only diagnostic closure at the 1.110 m rest waist ring is never drawn.
"""
from motion import *
from geometry import ray_hits,nearest
@njit(cache=True,nogil=True)
def probe(x,t,n,vertices,axes):
    b=refit(x,t,n)
    best=0.;count=0;ind=-1
    for j in vertices:
        q=x[j]
        if q[0]<b[0,0] or q[1]<b[0,1] or q[2]<b[0,2] or q[0]>b[0,3] or q[1]>b[0,4] or q[2]>b[0,5]:continue
        p=q[0],q[1],q[2]
        yes=0
        for k in range(6):
            yes+=ray_hits(x,t,n,b,0,p,axes[k],False)%2
            if k+1-yes>=3:break
            if yes>=4:
                count+=1
                a=nearest(x,t,n,b,0,p)
                if a>best:best=a;ind=j
                break
    return best,count,ind
def build(q):
    p,ids,w,t,z=q
    targets=((z==2)&(p[:,2]<1110.1))|(z==3)|(z>=10)
    tri=t[targets[t].all(1)]
    e=np.c_[tri.ravel(),np.roll(tri,-1,axis=1).ravel()]
    _,inv,cnt=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
    b=e[cnt[inv.ravel()]==1]
    ring=np.unique(b)
    assert len(b)==len(ring)==64 and abs(p[ring,2]-1110.).max()<.01
    t=np.vstack((tri,np.c_[b[:,1],b[:,0],np.full(len(b),len(p))])).astype('i')
    extended=np.vstack((p,p[ring].mean(0)))
    E=np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()]
    assert np.all(np.unique(np.sort(E,axis=1),axis=0,return_counts=True)[1]==2)
    rows,nodes,r=build_forest(extended,t,np.zeros(len(t),'i'))
    hands={}
    rig=[k['name']for k in json.loads((site/'full.json').read_bytes())['rig']]
    for label,j,i in [('L',41,8),('R',68,9)]:
        d=pivot[rig.index('DEF-Finger_Middle1.'+label)]-pivot[j]
        hands[label]=np.flatnonzero((z==i)&((p-pivot[j]*1000)@(d/np.linalg.norm(d))>15))
    return t[rows],nodes,ring,hands
def audit(key,cfg,surface):
    t,n,ring,hands=cfg
    axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
    clip,anim=read_anim(key)
    a,b,c=surface[:3]
    ranges={'body':slice(0,len(a))}
    D=deltas(Q/'Anatomy',key,ranges,len(anim))
    M=matrices(anim)
    def run(j):
        y=skin(a,b,c,M[j])
        x=shape(y.copy(),D,j)
        assert (x[hands['L']]==y[hands['L']]).all() and (x[hands['R']]==y[hands['R']]).all()
        def row(v):
            u=np.vstack((v,v[ring].mean(0)))
            return [probe(u,t,n,h,axes)for h in hands.values()]
        return row(y),row(x)
    with ThreadPoolExecutor(4) as pool:q=np.asarray([run(0),*pool.map(run,range(1,len(anim)))])
    data=[]
    for i in range(len(anim)):
        d=dict(id=key,F=i+1)
        for k,name in enumerate(('LBS','Auto')):
            for j,side in enumerate(hands):
                mm,count,idx=q[i,k,j]
                d.update({name+side+'_mm':round(float(mm),6),name+side+'_n':int(count),name+side+'_index':int(idx)})
        data.append(d)
    print(key,len(anim),np.round(q[:,:,:,0].max(0),4).tolist(),flush=True)
    return data
if __name__=='__main__':
    s=read_surface(Q/'Anatomy/body.npz','body')
    cfg=build(s)
    rows=[]
    for key in clips():
        if len(sys.argv)>1 and key not in sys.argv[1:]:continue
        rows.extend(audit(key,cfg,s))
    if len(sys.argv)==1:
        with (P/'palms.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)

