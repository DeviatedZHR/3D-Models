from model import *
from geometry import evaluate,cloth
from concurrent.futures import ThreadPoolExecutor
import argparse,time
def longest(x):
    return np.linalg.norm(x,axis=-1).max(-1)
def motion_metrics(P,rate):
    vel=np.r_[0.,longest(np.diff(P,axis=0))]*rate/1000
    acc=np.r_[0.,0.,longest(np.diff(P,n=2,axis=0))]*rate**2/1000
    return vel,acc
def check(c,z,mode,out,workers):
    t=time.time()
    id=c['id']
    mat=matrices(c,z)
    data=decoded(c) if mode=='auto' else {}
    T,normals,adj=z['quality']
    def one(f):
        M=mat[f]
        v=skin(z['p'],z['ids'],z['w'],M)
        dmax=dhand=0.
        if f in data:
            p=v.copy()
            apply(v,data[f])
            dmax=longest(v-p)
            dhand=longest(v[z['hand']]-p[z['hand']])
        counts,lengths=evaluate(v,*z['collision'])
        folds=cloth(v,T,M,z['ids'],z['w'],normals,adj)
        C=v[z['vertices']]
        D=C-p[z['vertices']] if f in data else np.zeros_like(C)
        return counts,lengths,folds,C,D,dmax,dhand,np.array([v[q]for q in z['shoes']])
    first=one(0)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows=[first,*pool.map(one,range(1,len(mat)))]
    counts,lengths,folds,C,D,dmax,dhand,feet=map(np.array,zip(*rows))
    vel,acc=motion_metrics(C,c['fps'])
    dvel,dacc=motion_metrics(D,c['fps'])
    floor=feet[:,:,:,2].min(2)
    # Evaluate horizontal drift of the same sole vertices while near the ground.
    near=(feet[1:,:,:,2]<=15)&(feet[:-1,:,:,2]<=15)
    travel=np.linalg.norm(np.diff(feet[:,:,:,:2],axis=0),axis=3)
    slip=np.r_[np.zeros((1,2)),np.where(near,travel,0).max(2)]
    marker=np.r_[np.zeros((1,2),bool),near.any(2)]
    payload=[M/(id+'.bin'),A/'character.glb.gz']
    if mode=='auto':payload+=[A/'lab'/(id+'-'+s+'.gz')for s in ['pose','collision']]
    meta=dict(**c,mode=mode,inputSHA={p.name:digest(p)for p in payload},rigSHA=hashlib.sha256(mat.tobytes()).hexdigest(),tri=len(T),adj=len(adj),groups=NAMES)
    np.savez_compressed(out/(id+'.npz'),meta=json.dumps(meta),hits=counts,views=lengths,folds=folds,vel=vel,acc=acc,dvel=dvel,dacc=dacc,dmax=dmax,dhand=dhand,floor=floor,slip=slip,near=marker)
    print(id,len(mat),round(time.time()-t,2),'s',flush=True)
    if c['split']=='dev':
        mx=lengths[:,:,:,0].max(2)
        print('geom   ',(counts[:,:,0]>0).sum(0).tolist(),'major',(mx>=12).sum(0).tolist(),'max',mx.max(0).round(1).tolist(),'solid',counts[:,:,3].max(0).round(2).tolist(),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['raw','auto'])
    parser.add_argument('split',choices=['dev','holdout'])
    parser.add_argument('--clip')
    parser.add_argument('--threads',default=8,type=int)
    parser.add_argument('--destination')
    opt=parser.parse_args()
    z=load()
    out=P/(opt.destination or opt.mode)/opt.split
    out.mkdir(parents=True,exist_ok=True)
    for c in json.loads((M/'clips.json').read_bytes()):
        if c['split']==opt.split and (not opt.clip or opt.clip==c['id']):
            check(c,z,opt.mode,out,opt.threads)

