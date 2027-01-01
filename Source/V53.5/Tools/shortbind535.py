"""Bind the fitted shorts to the V53.5 skin. Run after rig535.py and shorts535.py.
The rest surface is the corrected body.npy. The rig supplies weights in body
vertex order, even when its neck alignment is newer than that surface.
"""
from pathlib import Path
import numpy as np
import open3d as o
import sys
sys.dont_write_bytecode=True
from scipy.sparse import coo_matrix
T=Path(__file__).resolve().parents[1]/'Temp'

def closest(p,f,v):
    scene=o.t.geometry.RaycastingScene(nthreads=2)
    scene.add_triangles(np.ascontiguousarray(p,dtype='f'),np.ascontiguousarray(f,dtype=np.uint32))
    hits=scene.compute_closest_points(np.ascontiguousarray(v,dtype='f'),nthreads=2)
    uv=hits['primitive_uvs'].numpy().astype(float)
    b=np.clip(np.c_[1-uv.sum(1),uv],0,1)
    return f[hits['primitive_ids'].numpy()],b/b.sum(1)[:,None]

def smoothstep(a):
    t=np.clip(a,0.,1.)
    return t*t*(3-2*t)

def bind(p,f,names,idx,ws,v,t):
    # The two leg tubes separate below 860 mm; the saddle crosses the
    # midline above 864 mm. Isolate each corresponding body surface up to
    # the shared pelvic bridge before making a nearest triangle query.
    x,y,z=v.T
    target=((p[f,2]>740)&(p[f,2]<1110)&(abs(p[f,0])<225)).all(1)
    ff=f[target]
    ix=np.empty((len(v),3),int);bary=np.empty((len(v),3))
    for sg in [1,-1]:
        ids=(x*sg>0)&(z<890)
        same=ff[(p[ff,0]*sg>=0).all(1)]
        ix[ids],bary[ids]=closest(p,same,v[ids])
    ids=(z>=890)|(x==0)
    ix[ids],bary[ids]=closest(p,ff,v[ids])
    assert np.all((p[ix,0]*x[:,None]>=0)[z<890])
    # Interpolate the skin's complete original weights before reduction.
    weights=np.zeros((len(v),len(names)))
    np.add.at(weights,(np.arange(len(v))[:,None,None],idx[ix]),ws[ix]*bary[:,:,None])
    # Only the continuous central fabric may share hip rotations. Smooth
    # its weights over sewn edges, never by a Euclidean cross-leg search.
    i=t.ravel();j=np.roll(t,1,axis=1).ravel()
    keep=(x[i]*x[j]>=0)|((z[i]>861)&(z[j]>861))
    i,j=i[keep],j[keep]
    g=coo_matrix((1/np.maximum(np.linalg.norm(v[i]-v[j],axis=1),.01),(i,j)),shape=(len(v),len(v)))
    g=(g+g.T).tocsr()
    g=g.multiply(1/np.asarray(g.sum(1))).tocsr()
    mask=.06+.62*(1-smoothstep((abs(x)-4)/22))*smoothstep((z-856)/9)*(1-smoothstep((z-900)/32))
    for _ in range(5):weights+=mask[:,None]*(g@weights-weights)
    # Keep the entire separated leg tube strictly free of the opposite thigh.
    for sg,side,other in [(1,'.L','.R'),(-1,'.R','.L')]:
        factor=(x*sg>0)*(1-smoothstep((z-859)/13))
        for k,n in enumerate(names):
            if n.startswith(('DEF-Thigh','DEF-Knee','DEF-Foot')) and n.endswith(other):
                own=names.index(n[:-2]+side)
                move=weights[:,k]*factor
                weights[:,own]+=move
                weights[:,k]-=move
    # A geodesic partition along sewn edges spreads a step over the
    # shared saddle without ever mixing two disconnected leg tubes. Each
    # tube remains a hard constraint. Euclidean distance would jump the gap.
    from scipy.sparse.csgraph import dijkstra
    edges=np.unique(np.sort(np.c_[t.ravel(),np.roll(t,1,axis=1).ravel()],axis=1),axis=0)
    length=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
    graph=coo_matrix((length,edges.T),shape=(len(v),len(v))).tocsr()
    left,right=[dijkstra(graph,indices=np.flatnonzero((z<=859)&(x*sg>0)),
                         min_only=True,directed=False) for sg in [1,-1]]
    fraction=right/(left+right)
    saddle=(1-smoothstep((z-886)/24))*(1-smoothstep((abs(x)-8)/27))
    for base in ('DEF-Thigh_1','DEF-Thigh_2'):
        l=names.index(base+'.L');r=names.index(base+'.R')
        amount=weights[:,l]+weights[:,r]
        weights[:,l]=(1-saddle)*weights[:,l]+saddle*amount*fraction
        weights[:,r]=amount-weights[:,l]
    # On the rear turn, let the garment follow its own thigh a little
    # sooner than the purely geodesic blend. This retains clearance when
    # the legs rotate in opposite directions.
    rear=.60*smoothstep((z-859)/11)*(1-smoothstep((z-881)/19))
    rear*=smoothstep((y-44)/23)*(1-smoothstep((abs(x)-17)/17))
    for base in ('DEF-Thigh_1','DEF-Thigh_2'):
        l=names.index(base+'.L');r=names.index(base+'.R')
        amount=weights[:,l]+weights[:,r]
        weights[:,l]=(1-rear)*weights[:,l]+rear*amount*smoothstep(.5+x/39)
        weights[:,r]=amount-weights[:,l]
    order=np.argsort(-weights,axis=1,kind='stable')[:,:8].astype(np.int32)
    values=np.take_along_axis(weights,order,axis=1)
    values[values<1e-11]=0.
    values/=values.sum(1)[:,None]
    order[values==0]=0
    return order,values,ix,bary

def main():
    with np.load(T/'rig.npz') as r,np.load(T/'shorts.npz') as a:
        p=np.load(T/'body.npy') if (T/'body.npy').exists() else r['p']
        idx,ws=r['idx'],r['ws']
        f=r['f']; names=r['names'].tolist()
        v,t=a['p'],a['f']
    assert len(idx)==len(p)
    order,values,ix,bary=bind(p,f,names,idx,ws,v,t)
    assert (np.isfinite(values).all() and np.allclose(values.sum(1),1) and values.min()>=0)
    for sg,wrong in [(1,'.R'),(-1,'.L')]:
        m=(v[:,0]*sg>0)&(v[:,2]<=859)
        n=np.array([name.startswith('DEF-Thigh') and name.endswith(wrong) for name in names])
        assert not np.any((values[m]>0)&n[order[m]])
        print('side',sg,'isolated lower tube vertices',int(m.sum()),'opposite weight 0')
    print('influences',np.unique((values>0).sum(1),return_counts=True),'sum error',abs(values.sum(1)-1).max())
    np.savez(T/'shortbind.npz',idx=order,ws=values,source_indices=ix,barycentric=bary)
if __name__=='__main__':main()

