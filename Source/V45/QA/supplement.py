"""Additional diagnostics. These never enter or modify the frozen primary score."""
from model import *
from geometry import evaluate
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
import argparse

def length(x):
    return np.sqrt(np.sum(x*x,axis=-1))
def area(v,t):
    a,b,c=v[t].transpose(1,0,2)
    return length(np.cross(b-a,c-a))/2
def edges(t):
    return np.unique(np.sort(t[:,[(0,1),(1,2),(2,0)]].reshape(-1,2)),axis=0)
def dist(v,e):
    return length(v[e[:,0]]-v[e[:,1]])
def prep(z):
    p,o=z['p'],z['obj']
    t=z['collision'][0]
    q=o[t[:,0]]
    a=p[t].mean(1)
    f=t[(q==946)&(a[:,2]<1030)&(np.abs(a[:,1])>80)]
    key=(p[f].mean(1)[:,1]>0).astype(int)
    rows,nodes,roots=build_forest(p,f,key)
    part=(f[rows],nodes,np.array([[roots[0],roots[1],0,0,0,0,0]],'i'),np.ones(len(rows),bool),np.empty((0,3)),np.empty((0,3)),np.empty(0,'i'),1)
    shoulder=t[np.isin(q,S)&(a[:,2]>=1205)]
    shape=edges(shoulder)
    armpit=shoulder[(abs(p[shoulder].mean(1)[:,0])<179)&(p[shoulder].mean(1)[:,2]<1280)]
    armpit=armpit[area(p,armpit)>.1]
    shape=shape[dist(p,shape)>1.]
    under=np.flatnonzero(np.isin(o,C+[943,937,947]))
    kd=cKDTree(p[under])
    anchors={}
    for k in G+[957]:
        metal=edges(t[q==k])
        metal=metal[dist(p,metal)>1.]
        ix=np.flatnonzero(o==k)
        d,j=kd.query(p[ix])
        g=d<=8
        attach=np.c_[ix[g],under[j[g]]]
        if not len(attach):raise ValueError(str(k))
        anchors[k]=(attach,dist(p,attach),metal,dist(p,metal))
    meta=dict(front=int((key==0).sum()),rear=int((key==1).sum()),armpit=len(armpit),shoulder=len(shape),
              metal={k:[len(a[0]),len(a[2])]for k,a in anchors.items()})
    return part,shape,dist(p,shape),armpit,area(p,armpit),anchors,meta

def measure(c,z,extra,mode,out):
    part,shape,d0,armpit,s0,anchors,meta=extra
    mat=matrices(c,z)
    blocks=decoded(c) if mode=='auto' else {}
    def one(frame):
        v=skin(z['p'],z['ids'],z['w'],mat[frame])
        apply(v,blocks.get(frame,[]))
        cnt,_=evaluate(v,*part)
        lengths=dist(v,shape)/d0
        ratio=area(v,armpit)/s0
        record=dict(frontRearPairs=cnt[0,0],frontRearMM=cnt[0,1],shoulderP99=np.quantile(lengths,.99),shoulderPeak=lengths.max(),armpitP1=np.quantile(ratio,.01),armpitHalf=(ratio<.5).sum())
        for k,(attach,g0,metal,e0) in anchors.items():
            err=np.abs(dist(v,attach)-g0)
            change=np.abs(dist(v,metal)/e0-1)
            record['mount'+str(k)]=np.quantile(err,.95)
            record['mountMax'+str(k)]=err.max()
            record['length'+str(k)]=np.quantile(change,.99)
        return record
    with ThreadPoolExecutor(max_workers=5)as pool:
        frames=list(pool.map(one,range(len(mat))))
    a={k:np.array([r[k] for r in frames])for k in frames[0]}
    np.savez_compressed(out/(c['id']+'-extra.npz'),spec=json.dumps(meta),**a)
    print(c['id'],len(frames),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['raw','auto']);a.add_argument('split',choices=['dev','holdout'])
    opt=a.parse_args()
    z=load();extra=prep(z);print(extra[-1])
    for c in json.loads((M/'clips.json').read_bytes()):
        if c['split']==opt.split:measure(c,z,extra,opt.mode,P/opt.mode/opt.split)

