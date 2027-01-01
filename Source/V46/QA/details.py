"""Independent local stress and contact decomposition for the V46 cross-checks."""
from groups import *
from time import perf_counter
from geometry import skin,cloth,evaluate,build_forest
from projection import support
from concurrent.futures import ThreadPoolExecutor
from numba import njit
from math import sqrt
from geometry import dot,diff,cross
MATERIAL={'white':[946],'coat':[940,944],'arms':[938,939,941,942]}
PAIR=['RH849','RH850','LH849','LH850','frontBack','frontWhite','backWhite']
AUX=['shellWhite','shellCoat','shellSleeve','shellHand','shell849','shell850']
SCORES=['thin','flat','back','fold90','fold150','areaRatio','minAreaRatio','maxAreaRatio','litres','edgeMin','edgeMax','e150','e200','e50','e10']
@njit(cache=True,nogil=True)
def shape(v,t,n,e,L):
    a,b,d,lo,hi=0.,0.,0.,1.e8,0.
    for i in range(len(t)):
        p,q,r=v[t[i,0]],v[t[i,1]],v[t[i,2]]
        N=cross(diff(q,p),diff(r,p))
        m=sqrt(dot(N,N))
        f=m/n[i,3]
        a+=m;b+=n[i,3]
        d+=dot(N,p)
        lo=min(lo,f);hi=max(hi,f)
    BIG=HUGE=SMALL=TINY=0
    small,large=1.e8,0.
    for i in range(len(e)):
        x=diff(v[e[i,0]],v[e[i,1]])
        g=sqrt(dot(x,x))/L[i]
        small=min(small,g);large=max(large,g)
        BIG+=int(g>1.5);HUGE+=int(g>2);SMALL+=int(g<.5);TINY+=int(g<.1)
    return a/b,lo,hi,d/6e6,small,large,BIG,HUGE,SMALL,TINY

def prepare(z,s):
    p,o=z['p'],z['obj']
    t,n,adj=z['quality']
    regions={};desc={}
    def spec(tag,x,tt,nn,aa):
        e=supplement.edges(tt);L=supplement.dist(x,e);ok=L>=1.
        regions[tag]=(tt,nn,aa,e[ok],L[ok],np.unique(tt))
        desc[tag]=dict(tri=len(tt),adj=len(aa),edges=int(ok.sum()),vertices=len(np.unique(tt)))
    for tag,objs in MATERIAL.items():
        mask=np.isin(o[t[:,0]],objs)
        ix=np.full(len(t),-1,'i')
        ix[mask]=np.arange(mask.sum())
        a=ix[adj]
        spec(tag,p,t[mask],n[mask],a[(a>=0).all(1)])
    x,ids,w,tri=s
    a,b,c=x[tri].transpose(1,0,2)
    N=np.cross(b-a,c-a);l=np.linalg.norm(N,axis=1)
    assert l.min()>0
    n0=np.c_[N/l[:,None],l]
    e=tri[:,[(0,1),(1,2),(2,0)]].reshape(-1,2)
    u,counts=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    marks={};hinges=[];wrong=0
    for h,(a,b) in enumerate(e):
        i=h//3
        if (a,b)in marks:wrong+=1
        if (b,a)in marks:
            j=marks[b,a]
            if np.dot(n0[i,:3],n0[j,:3])>np.cos(np.pi/12):hinges.append((j,i))
        marks[a,b]=i
    spec('shell',x,tri,n0,np.array(hinges,'i'))
    desc['shell'].update(boundary=int((counts==1).sum()),nonmanifold=int((counts>2).sum()),orientationConflicts=wrong,restLitres=float((N*x[tri[:,0]]).sum()/6e6),restEuler=len(x)-len(u)+len(tri),sha=digest(Q/'Body'/'support.npz'))
    T,nodes,pairs,allow,eyes,axes,indices,_=z['collision']
    pp=pairs[np.isin(pairs[:,2],[3,8])].copy()
    pp[:,2]=np.arange(len(PAIR))
    separate=T,nodes,pp,allow,eyes,axes,indices,len(PAIR)
    # Additional intersections with the support. No occlusion classification for assembly contacts.
    key=o[T[:,0]]
    lbl=np.full(len(T),-1,'i')
    for i,kk in enumerate([[946],[940,944],[938,939,941,942],[844,848],[849],[850]]):lbl[np.isin(key,kk)]=i
    lbl[(lbl==3)&~allow]=-1
    F=np.vstack((T,tri+len(p)))
    labels=np.r_[lbl,np.full(len(tri),6,'i')]
    rows,nn,roots=build_forest(np.vstack((p,x)),F,labels)
    pp=np.array([[roots[6],roots[i],i,0,0,0,0]for i in range(len(AUX))],'i')
    auxiliary=F[rows],nn,pp,np.ones(len(rows),bool),np.empty((0,3)),axes,np.empty(0,'i'),len(AUX)
    part=supplement.prep(z)[0]
    return regions,desc,separate,auxiliary,part,np.flatnonzero(np.isin(o,[844,848,849,850]))
def check(c,mode,z,s,config):
    select(c,mode)
    now=perf_counter()
    m=model.matrices(c,z)
    payload=model.decoded(c) if mode!='raw' else {}
    regions,desc,separate,auxiliary,part,body=config
    def frame(i):
        M=m[i]
        v=skin(z['p'],z['ids'],z['w'],M)
        r=v.copy()
        model.apply(v,payload.get(i,[]))
        diff=np.linalg.norm(v-r,axis=1)
        q=diff[diff>.00001]
        row=dict(changed=len(q),p95Active=np.percentile(q,95)if len(q)else 0.,p95Mesh=np.percentile(diff,95)if len(q)else 0.,maxMesh=diff.max(),peakVertex=np.argmax(diff),peakObject=z['obj'][np.argmax(diff)] if len(q)else -1,bodyChange=diff[body].max())
        b=skin(s[0],s[1],s[2],M)
        for tag,(t,n,adj,e,L,ix)in regions.items():
            shell=tag=='shell'
            x=b if shell else v
            stats=cloth(x,t,M,s[1]if shell else z['ids'],s[2]if shell else z['w'],n,adj)+shape(x,t,n,e,L)
            for k,val in zip(SCORES,stats):
                if k=='litres'and not shell:continue
                row[tag+'_'+k]=val
            if not shell:
                row[tag+'_peak']=diff[ix].max()
                row[tag+'_p95']=np.percentile(diff[ix],95)
                row[tag+'_changed']=(diff[ix]>.00001).sum()
        hits,views=evaluate(v,*separate)
        for j,k in enumerate(PAIR):
            row[k+'_pairs']=int(hits[j,0])
            row[k+'_mm']=hits[j,1]
            row[k+'_span']=hits[j,2]
            row[k+'_proj']=views[j,:,0].max()
        hits,_=evaluate(v,*part)
        row['whiteFrontRear_pairs']=int(hits[0,0]);row['whiteFrontRear_mm']=hits[0,1]
        hits,_=evaluate(np.vstack((v,b)),*auxiliary)
        for j,k in enumerate(AUX):
            row[k+'_pairs']=int(hits[j,0])
            row[k+'_mm']=hits[j,1]
            row[k+'_span']=hits[j,2]
        return row
    with ThreadPoolExecutor(max_workers=7) as pool:rows=[frame(0),*pool.map(frame,range(1,len(m)))]
    dest=P/mode
    dest.mkdir(exist_ok=True)
    data={k:np.array([r[k]for r in rows]) for k in rows[0]}
    np.savez_compressed(dest/(c['id']+'-details.npz'),spec=json.dumps(desc),**data)
    print(c['id'],mode,len(rows),round(perf_counter()-now,2),round(data['white_peak'].max(),1),data['white_fold150'].max(),data['white_e200'].max(),data['bodyChange'].max(),flush=True)
if __name__=='__main__':
    s=support();z=model.load();config=prepare(z,s)
    print(json.dumps(config[1]),flush=True)
    mode=sys.argv[1]
    for c in items(mode,sys.argv[2:]):check(c,mode,z,s,config)

