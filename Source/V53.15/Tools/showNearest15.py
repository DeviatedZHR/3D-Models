"""Follow up the peak first-hit distances on the 3135 shared skin samples.
For four diagnostic poses only, compare a ray along the skin normal with
unsigned nearest-point distance. Does not replace signed layer checks.
"""
from showUpper import *


def inspect(tag):
    cache = H if tag == 'B1' else T
    w = np.load(cache/(tag+'.npy'), mmap_mode='r')
    with np.load(cache/(tag+'_dress.npz')) as cloth:
        v, f = cloth['p'], cloth['f']
    with np.load(H/'showUpper14.npz') as l:
        faces = l['faces']
    raw = json.loads((A/f'showUpper{tag}.json').read_text())
    peak = int(max(raw['gaps'],key=lambda j:raw['gaps'][j][3]))
    rows = {}
    for i in dict.fromkeys([171, 37, 130, peak]):
        fi = f[i] if f.ndim==3 else f
        p, n = sample(w[i][faces])
        scene = tree(v[i],fi[np.any(fi,axis=1)])
        d = rays(scene,p,n)
        h = int(d.argmax())
        assert abs(float(d[h])-raw['gaps'][str(i)][3])<.0001
        q = ray.core.Tensor.from_numpy(np.ascontiguousarray(p,'f'))
        cp = scene.compute_distance(q,nthreads=1).numpy()
        assert np.isfinite(cp).all() and len(cp)==len(d)==raw['pool']
        rows[str(i)] = {
            'normal_max_sample': h,
            'normal_max_position_mm':p[h].astype(float).round(5).tolist(),
            'normal_max_mm': float(d[h]),
            'nearest_at_normal_max_mm':float(cp[h]),
            'nearest_max_sample':int(cp.argmax()),
            'nearest_max_mm':float(cp.max()),
            'nearest_over_1_mm':np.flatnonzero(cp>1).tolist(),
            'nearest_over_5_mm':np.flatnonzero(cp>5).tolist(),
        }
    return dict(pool=raw['pool'],peak_frame=peak,rows=rows)

if __name__=='__main__':
    result={tag:inspect(tag) for tag in ('B1','C1')}
    print('Identical peak sample measurements',result['B1']==result['C1'])
    (A/'showNearest15.json').write_text(json.dumps(result,indent=2),encoding='utf8')
