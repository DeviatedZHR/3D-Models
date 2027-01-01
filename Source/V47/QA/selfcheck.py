"""Report real crossing of non-neighbouring triangles after excluding shared rest corners."""
from groups import *
from geometry import crossing,skin,build_forest,refit
from numba import njit
from projection import support
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
@njit(cache=True,nogil=True)
def collisions(v,t,corner,n,roots):
    bounds=refit(v,t,n)
    stack=np.empty((128,2),np.int32)
    out=np.zeros((len(roots),3))
    for g in range(len(roots)):
        stack[0,0]=stack[0,1]=roots[g]
        total=count=depth=0.
        top=1
        while top:
            top-=1
            x,y=stack[top,0],stack[top,1]
            if x>y:continue
            if bounds[x,0]>bounds[y,3] or bounds[x,3]<bounds[y,0] or bounds[x,1]>bounds[y,4] or bounds[x,4]<bounds[y,1] or bounds[x,2]>bounds[y,5] or bounds[x,5]<bounds[y,2]:continue
            if x==y and n[x,2]==0:
                a,b=x+1,n[x,1]
                stack[top,0],stack[top,1]=a,a
                stack[top+1,0],stack[top+1,1]=a,b
                stack[top+2,0],stack[top+2,1]=b,b
                top+=3
                continue
            if n[x,2]==0 or n[y,2]==0:
                if n[x,2]==0 and (n[y,2]>0 or n[x,0]-x>=n[y,0]-y):
                    stack[top,0],stack[top,1]=x+1,y
                    stack[top+1,0],stack[top+1,1]=n[x,1],y
                else:
                    stack[top,0],stack[top,1]=x,y+1
                    stack[top+1,0],stack[top+1,1]=x,n[y,1]
                top+=2
                continue
            for i in range(n[x,1],n[x,1]+n[x,2]):
                for j in range(max(i+1,n[y,1]),n[y,1]+n[y,2]):
                    skip=False
                    for a in range(3):
                        u=corner[i,a]
                        if u==corner[j,0] or u==corner[j,1] or u==corner[j,2]:skip=True;break
                    if skip:continue
                    p,l,dist,h=crossing(v,t,i,j)
                    if dist>0:
                        total+=dist;count+=1;depth=max(depth,h)
        out[g,0]=count
        out[g,1]=total
        out[g,2]=depth
    return out
names=['self946','self940','self944','selfSupport']
def prepare(z,s):
    t=z['collision'][0]
    q=z['obj'][t[:,0]]
    tri=np.vstack((t,s[3]+len(z['p'])))
    labels=np.r_[q,np.full(len(s[3]),9999,'i')]
    tags=[946,940,944,9999]
    labels[~np.isin(labels,tags)]=-1
    p=np.vstack((z['p'],s[0]))
    rows,n,roots=build_forest(p,tri,labels)
    t=tri[rows]
    _,compact=np.unique(p.round(3),axis=0,return_inverse=True)
    pack=(t,compact[t],n,np.array([roots[i]for i in tags],'i'))
    return pack,collisions(p,*pack)
def go(c,mode,z,s,config):
    select(c,mode)
    start=perf_counter()
    M=model.matrices(c,z)
    values=model.decoded(c) if mode!='raw' else {}
    def one(i):
        v=skin(z['p'],z['ids'],z['w'],M[i])
        model.apply(v,values.get(i,[]))
        b=skin(s[0],s[1],s[2],M[i])
        return collisions(np.vstack((v,b)),*config[0])
    with ThreadPoolExecutor(max_workers=7)as pool:
        results=np.array([one(0),*pool.map(one,range(1,len(M)))])
    d={k+'_'+s:results[:,i,j]for i,k in enumerate(names)for j,s in enumerate(['pairs','mm','span'])}
    (P/mode).mkdir(exist_ok=True)
    np.savez_compressed(P/mode/(c['id']+'-self.npz'),rest=config[1],sha=digest(Q/'Body'/'support.npz'),**d)
    print(c['id'],mode,len(results),round(perf_counter()-start,2),'frames',(results[:,:,0]>0).sum(0),'peak mm',results[:,:,1].max(0).round(1),flush=True)
if __name__=='__main__':
    mode=sys.argv[1];s=support();z=model.load();config=prepare(z,s)
    print('rest',config[1])
    for c in items(mode,sys.argv[2:]):go(c,mode,z,s,config)

