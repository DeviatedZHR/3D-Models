"""Optional development diagnostics for individual scarf/metal parts."""
from model import *
from geometry import evaluate
from concurrent.futures import ThreadPoolExecutor
z=load()
t,n,pairs,h,e,a,idx,_=z['collision']
p=pairs[np.isin(pairs[:,2],[1,2])].copy()
p[:,2]=np.tile(np.arange(3),4)+np.repeat([0,3],6)
for key in ['speed','soft','left','happy']:
    c=next(c for c in json.loads((M/'clips.json').read_bytes()) if c['id']==key and c['split']=='dev')
    mat=matrices(c,z)
    blocks=decoded(c)
    first=json.loads(str(np.load(P/'auto'/'dev'/(key+'.npz'))['meta']))['inputSHA']
    print(key,'first solution',digest(A/'lab'/(key+'-collision.gz'))==first[key+'-collision.gz'])
    def one(i):
        v=apply(skin(z['p'],z['ids'],z['w'],mat[i]),blocks.get(i,[]))
        x,y=evaluate(v,t,n,p,h,e,a,idx,6)
        return x[:,0],y[:,:,0].max(1)
    with ThreadPoolExecutor(max_workers=6)as pool:
        hits,view=map(np.array,zip(*pool.map(one,range(len(mat)))))
    print('geom',(hits>0).sum(0),'major',(view>=12).sum(0),'peak',view.max(0).round(2),'argmax',view.argmax(0),flush=True)

