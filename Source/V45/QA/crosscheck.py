"""Optional cross-check against Blender BVHTree for six fixed development frames."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
cache=P/'Scratch'
cases={'both':157,'happy':48,'left':36,'back':4,'speed':55,'soft':50}
if 'bpy' not in sys.modules:
    from model import load,matrices,skin,M
    z=load()
    cache.mkdir(exist_ok=True)
    t,n,pairs,hand,*_=z['collision']
    np.savez(cache/'tree.npz',t=t,n=n,pairs=pairs,hand=hand)
    for c in json.loads((M/'clips.json').read_bytes()):
        if c['split']!='dev':continue
        key=c['id']
        f=cases[key]
        v=skin(z['p'],z['ids'],z['w'],matrices(c,z)[f])
        h=np.load(P/'raw'/'dev'/(key+'.npz'))['hits'][f,:,0]
        np.savez(cache/(key+'.npz'),v=v,h=h)
else:
    from mathutils.bvhtree import BVHTree
    data=dict(np.load(cache/'tree.npz'))
    n=data['n'];t=data['t']
    out={}
    for key,f in cases.items():
        z=dict(np.load(cache/(key+'.npz')))
        v=z['v'].tolist()
        hits=np.zeros_like(z['h'])
        b={}
        def make(root,hand):
            k=(root,hand)
            if k not in b:
                leaves=n[root:n[root,0]]
                q=np.r_[tuple(np.arange(s,s+c)for _,s,c in leaves if c>0)]
                if hand:q=q[data['hand'][q]]
                b[k]=BVHTree.FromPolygons(v,t[q].tolist(),all_triangles=True)
            return b[k]
        for a,b1,g,use_h,*other in data['pairs']:
            hits[g]+=len(make(a,use_h).overlap(make(b1,0)))
        print(key,f,z['h'],hits,flush=True)
        out[key]=dict(frame=f,blender=hits.tolist(),audit=z['h'].tolist())
    (P/'crosscheck.json').write_text(json.dumps(out,indent=1))

