"""Geometry precision test only. Compare A_ slot of C pack against native float32 anatomy."""
from pathlib import Path
import os,sys,json,hashlib,argparse
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):os.environ[k]='1'
import numpy as np
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(clip):
    orig=ROOT/'V49/Cache/Anatomy/Delta'/(clip+'.npz')
    pack=P.parent/'pack'/(clip+'_C.npz')
    h={f.relative_to(ROOT).as_posix():sha(f) for f in (Path(__file__).resolve(),orig,pack)}
    assert h[pack.relative_to(ROOT).as_posix()]==json.loads(pack.with_suffix('.json').read_bytes())['sha']
    state=json.loads((P.parent/'baseline'/(clip+'.json')).read_bytes())
    assert state['ok'] and h[orig.relative_to(ROOT).as_posix()]==state['refs'][orig.relative_to(ROOT).as_posix()]
    out={'sha256':h,'clip':clip}
    with np.load(orig)as a,np.load(pack)as b:
        for name in ('body','shorts'):
            x=a[name];y=b['A_'+name]
            assert np.array_equal(a[name+'_idx'],b['A_'+name+'_idx'])
            assert x.dtype==np.float32 and y.dtype==np.int16 and x.shape==y.shape
            assert np.array_equal(np.rint(x*1e5).astype('<i2'),y)
            delta=y.astype(float)*.01-x.astype(float)*1000
            d=np.linalg.norm(delta,axis=2)
            i,j=np.unravel_index(d.argmax(),d.shape)
            out[name]=dict(shape=list(x.shape),index_equal=True,int16_equal=True,
                max_euclidean_mm=float(d[i,j]),max_axis_mm=float(abs(delta).max()),
                peak_frame=int(i+1),peak_vertex=int(a[name+'_idx'][j]))
    print(out)
    with (P/(clip+'_precision.json')).open('x',encoding='utf8')as f:json.dump(out,f,indent=1)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('clip',choices=['seat','rise'])
    verify(a.parse_args().clip)

