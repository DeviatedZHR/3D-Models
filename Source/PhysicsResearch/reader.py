"""Read-only V49 frozen replay. World positions in metres; GLB local vertex ids.

0 = continuous body, -1 = shorts. Historical frame numbers are Blender labels.
Use python -B to avoid cache files. No solver invocation and no disk writes.
"""
from pathlib import Path
import os, sys
sys.dont_write_bytecode = True
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
from functools import lru_cache
import numpy as np
from scipy.spatial import cKDTree

root=Path(__file__).resolve().parent.parent/'V49'
engine=root/'Physics'/'engine'
sys.path.insert(0,str(engine.parent))
from engine import skin as gl, legacy_input as old
assert Path(gl.__file__).resolve()==engine/'skin.py'
motion=root/'Motion'/'Clips'
web=root/'Model'/'Web'
cache=root/'Cache'
mesh={0:'body',-1:'shorts'}
default_keys=(938,939,943,940,937,941,942,944,946,0)
anatomy={k:dict(np.load(root/f'Physics/Anatomy/{name}.npz')) for k,name in mesh.items()}
regions=anatomy[0]['region']
objects=np.full(gl.meta['n'],-1,int)
for name,(start,n) in gl.meta['objs'].items():
    objects[start:start+n]=int(name.removeprefix('Game_'))
assert objects.min()>=0

def inputs(clip):
    files=[engine/'__init__.py',engine/'skin.py',engine/'legacy_input.py',
           web/'static-full.json',web/'character-static.glb.gz',
           motion/f'{clip}.bin',cache/f'Anatomy/Delta/{clip}.npz']
    files.extend(root/f'Physics/Anatomy/{x}.npz' for x in mesh.values())
    if clip=='legacy':
        files.extend([web/'turn.json',motion/'full.gz',motion/'turn.gz',
                      cache/'Web/full-contact.gz',cache/'Web/turn-contact.gz',
                      cache/'SolverOutput/legacy-overlay.gz'])
    else:
        files.extend(cache/f'SolverOutput/{clip}-{key}.gz' for key in ('pose','collision'))
    return files

def rest(k):
    if k in mesh:return anatomy[k]['pos'].astype(float)
    return gl.xyz[gl.sel(k)].copy()

def faces(k):
    if k in mesh:return anatomy[k]['faces'].copy()
    return gl.tris(k)

def boundary_edges(k):
    """Join UV duplicates in rest space solely for edge incidence."""
    _,first,labels=np.unique(np.round(rest(k),6),axis=0,return_index=True,return_inverse=True)
    f=labels.ravel()[faces(k)]
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    unique,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    return first[unique[count==1]]

def seam(k=938,j=943):
    """Use actual paired boundary edges, inclusive of their end vertices."""
    a=boundary_edges(k);b=boundary_edges(j)
    x=rest(k);ids=np.unique(b)
    d,m=cKDTree(rest(j)[ids]).query(x)
    dest=ids[m]
    edges={tuple(sorted(row)) for row in b}
    good=a[(d[a]<.0001).all(axis=1)]
    src=np.unique(np.asarray([e for e in good if tuple(sorted(dest[e])) in edges],int))
    return src,dest[src]

def frame_ids(clip,frames):
    f=np.atleast_1d(np.asarray(frames,dtype=int))
    if f.ndim!=1 or len(f)==0:raise ValueError('Expected non-empty frame list')
    if clip=='legacy':
        if not (((f>=701)&(f<=1276))|((f>=1301)&(f<=1397))).all():
            raise ValueError('Historical frames: 701–1276 or 1301–1397')
        return np.where(f<=1276,f-701,f-1301+576)
    return f-1

@lru_cache(maxsize=1)
def _load(clip):
    if not clip.isascii() or not clip.isalnum():raise ValueError('Invalid clip key')
    anim=np.fromfile(motion/f'{clip}.bin',dtype='<f4').reshape(-1,156,7)
    packs=cache/'SolverOutput'
    def packet(suffix):
        return old.decode(packs/f'{clip}-{suffix}.gz',objects,len(anim))[0]
    if clip=='legacy':
        blocks,base=old.read(anim)
        extra=packet('overlay')
    else:
        blocks=[];base=packet('pose');extra=packet('collision')
    return anim,blocks,base,extra

def _skin(x,ids,weights,R,B):
    """LBS for static or per-frame positions. Avoid full T × V × 4 × 3 × 3 buffers."""
    out=np.zeros((len(R),len(ids),3))
    for a in range(4):
        j=ids[:,a]
        # Process short windows to cap memory of the gather for the full skin.
        for start in range(0,len(R),8):
            sl=slice(start,start+8)
            local=(x[None] if x.ndim==2 else x[sl])-gl.bind[j]
            out[sl]+=weights[None,:,a,None]*(
                np.einsum('fnij,fnj->fni',R[sl][:,j],local)+B[sl][:,j])
    return out

def read(clip,frames,overlay=True,keys=default_keys):
    """Return {object_id: float64 [T, V, 3]}. Disabling overlay keeps historical
    Fit and original contacts or, on non-historical tracks, pose only.
    """
    anim,blocks,base,extra=_load(clip)
    f=frame_ids(clip,frames)
    if f.min()<0 or f.max()>=len(anim):raise ValueError('Frame out of bounds')
    R,B=gl.matrices(anim[f]);out={}
    for k in keys:
        if k in mesh:
            data=anatomy[k];label=mesh[k]
            u=_skin(rest(k),data['ids'],data['weights'],R,B)
            with np.load(cache/f'Anatomy/Delta/{clip}.npz') as delta:
                u[:,delta[label+'_idx']]+=delta[label][f]
            out[k]=u
            continue
        s=gl.sel(k)
        if blocks:
            p=np.broadcast_to(rest(k),(len(f),s.stop-s.start,3)).copy()
            for ids,vec,unit,curve in blocks:
                mask=(ids>=s.start)&(ids<s.stop)
                if mask.any():
                    p[:,ids[mask]-s.start]+=vec[None,mask]*(curve[f,None,None].astype(float)*unit)
            pos=_skin(p,gl.ids[s],gl.w[s],R,B)
        else:
            pos=gl.skin(R,B,k)
        for track in ((base,extra) if overlay else (base,)):
            for t,row in enumerate(f):
                for ids,dx in track.get(row,()):
                    if len(ids) and s.start<=ids[0]<s.stop:
                        pos[t,ids-s.start]+=dx*.00001
        out[k]=pos
    return out

if __name__=='__main__':
    i,j=seam()
    print('seam (L/R)',len(i),len(seam(939)[0]))
    assert len(i)==33
    for flag,expected in [(False,[.86,1.41]),(True,[89.89,117.98])]:
        x=read('legacy',[749],overlay=flag,keys=(938,943))
        d=np.linalg.norm(x[938][0,i]-x[943][0,j],axis=-1)*1000
        print('F749',flag,'median and max (mm)',np.median(d),max(d))
        assert np.allclose([np.median(d),max(d)],expected,atol=.01)
