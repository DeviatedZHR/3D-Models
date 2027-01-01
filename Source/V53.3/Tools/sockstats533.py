"""Lower-limb overlap audit. Blender -b --factory-startup -P Tools/sockstats533.py
Reuses the same overlap test as hits533, on a dedicated lower-leg pairing list.
The shoe-rim tests are diagnostics. Layered footwear has intentional overlap.
"""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
import hits533 as hit
import numpy as np
pairs=dict(starR='0966/0960',starL='0965/0959',skinSockR='0972/0960',skinSockL='0972/0959',
           sockSelfR='0960/0960',sockSelfL='0959/0959',sockPair='0960/0959',shoeSockR='0960/0963',shoeSockL='0959/0961')
def sample(k,quick=False):
    p=hit.T
    d=dict(np.load(p/f'{k}.npz'));v=np.load(p/f'film{k}.npy',mmap_mode='r');fs=np.load(p/f'tris{k}.npy',mmap_mode='r')
    assert np.array_equal(v[d['frames']],d['v'])
    select=(0,1,37,130,140,149,150,160,166,170,171) if quick else range(172)
    jobs=hit.parts;hit.parts=pairs
    order=sorted(set('/'.join(pairs.values()).split('/')))
    # Remove all non-participating faces up front. Keep a skin triangle if it
    # contains at least one vertex on the legs below Z760 in the rest pose.
    lab=d['ids'][d['part']];skin=(lab=='0972');trim=np.isin(lab,order)&(~skin|(v[0,:,2]<760))
    # Per-part bounds do not depend on pose.
    indexes={n:np.flatnonzero(lab==n)for n in order}
    for idx in indexes.values():assert np.all(np.diff(idx)==1)
    values={}
    neutral=np.load(p/f'natural{k}.npz')['v'][0]
    try:
        for j in select:
            f=fs[j] if j!=171 else d['f']
            vj=v[j] if j!=171 else neutral
            # Guard that the culled skin is safely outside stocking AABBs.
            keep=trim[f].any(1)
            inactive=f[(~keep)&skin[f[:,0]]]
            stockings=np.r_[indexes['0959'],indexes['0960']]
            sx=vj[stockings]
            if not (vj[inactive,2].min()>sx[:,2].max()+1):
                keep=keep|skin[f[:,0]]
            faces=f[keep]
            geo={}
            for n,idx in indexes.items():
                sl=slice(int(idx[0]),int(idx[-1])+1)
                t=faces[(faces[:,0]>=idx[0])&(faces[:,0]<=idx[-1])]-idx[0]
                assert t.min()>=0 and t.max()<len(idx)
                geo[n]=sl,t,t.tolist()
            values[j]=hit.sample(vj,geo)
    finally:
        hit.parts=jobs
    rows={key:[values[j][key]for j in select] for key in pairs}
    summary={}
    for key,row in rows.items():
        act=[n for n in select if 1<=n<=170]
        where=[n for n in act if values[n][key]>0]
        summary[key]=dict(n=len(where),frames=where,peak=max(values[n][key] for n in act),F000=values[0][key],F171=values[171][key])
    print(k,{key:(x['n'],x['peak']) for key,x in summary.items()},flush=True)
    return dict(summary=summary,tri_pairs=rows,frame_numbers=list(select))
if __name__=='__main__':
    quick='--smoke'in sys.argv
    out=dict(tests=pairs,models={})
    out['method']='Blender BVH on F000, F001-170 and F171. Same topology and shared-vertex filtering as hits533.py. Counts are overlapping triangle pairs. Summary n and peak apply only to F001-170. Includes diagnostics for the shoe interiors and sock/shoe tops. F171 uses the rest triangulation on the natural pose.'
    for k in (['S0'] if quick else ['S0','S1']):out['models'][k]=sample(k,quick)
    if not quick:
        (hit.A/'sockstats533.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False),'utf8')
