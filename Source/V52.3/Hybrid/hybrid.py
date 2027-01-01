"""G0 source builder. Python + NumPy. Coordinates in metres, distances in mm."""
import hashlib, sys, json
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
REF = D.parents[1] / "V52.2"
G0 = D / "G0.npz"
INPUTS = {
    'Body/F2.npz':'24ab46697a656889c23975a930edba648fe5ace2307e1d43ce3d7457e84d2a3e',
    'Body/F3.npz':'338b6dbba19ac3d50233f57de7e7db300a6bc5592fd7316844b415d27340547e',
    'White/F2.npz':'d34e74ebbafd0e551e3702fdc12683f5ebd169e0ba0035a951a1c52d839cabb4',
    'White/F3.npz':'a633873915197ab4c15d318737fdff9c9e1dcadccdb630843853280c4a661cc1',
    'Mapping/F2.npz':'4de1754911f79c1f593012c51591fc89d46ca3ebc7d0519148932d1b84fd3244',
    'Mapping/F3.npz':'2af6184f036caa797cc1b864e5aff84d947206b9a80f82962e66c02f50b942df',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inputs():
    out = {}
    for path, digest in INPUTS.items():
        assert sha(REF / path) == digest, path
        with np.load(REF / path, allow_pickle=False) as data:
            out[path[:-4]] = dict(data)
    return out

def normals(p, f):
    a,b,c = (p.astype('f8')[f]*1000).transpose(1,0,2)
    n = np.cross(b-a,c-a)
    length = np.linalg.norm(n,axis=1)
    assert length.min() > 0
    return n/length[:,None], length/2

def compose(src):
    out = {}
    stats = {}
    for name, folder, tag, key, count in [
        ('Body','Body','0972','Game_0972',375), ('Dress','White','Dress','Dress_p',382)
    ]:
        a,b = [src[folder+'/'+v][key] for v in ('F2','F3')]
        f = src['Mapping/F2'][tag+'_f']
        assert np.array_equal(f,src['Mapping/F3'][tag+'_f'])
        for version, coordinates in [('F2',a),('F3',b)]:
            diff = src['Mapping/'+version][tag+'_p'] - coordinates
            assert np.linalg.norm(diff,axis=1).max() < 1e-6
        x,y,z = a.T
        # The F3 anterior field already tapers to zero at |x|=108 mm, y=-20 mm,
        # z=1174 and 1310 mm. Select only that field, never the cap or the back.
        mask = (z>1.174)&(z<1.310)&(y<0)&(abs(x)<.109)
        changed = mask & np.any(a!=b,axis=1)
        assert changed.sum()==count
        q = np.where(mask[:,None],b,a)
        assert not np.any((q!=a)[(z>=1.310)|(z<=1.174)|(y>=0)])
        assert np.array_equal(q[mask],b[mask])
        if name=='Dress':
            for version in ('F2','F3'):
                assert np.array_equal(src['White/'+version]['Dress_f'],f)
            # Retain F2 UVs for registered fabric and registered armhole stitching.
            out['Dress_uv'] = src['White/F2']['Dress_uv']
        out[name+'_p'] = q
        out[name+'_f'] = f
        out[name+'_ids'] = np.flatnonzero(changed).astype('<i4')
        n,area = normals(q,f)
        ref,baseline = normals(a,f)
        cos = np.sum(n*ref,axis=1)
        assert cos.min() > 0
        stats[name] = dict(vertices=len(a),triangles=len(f),moved=int(changed.sum()),
            z_range_mm=(np.array([z[changed].min(),z[changed].max()],float)*1000).tolist(),
            max_delta_mm=float(np.linalg.norm((q.astype(float)-a)*1000,axis=1).max()),
            min_area_mm2=float(area.min()), min_area_ratio=float((area/baseline).min()),
            max_area_ratio=float((area/baseline).max()),
            max_normal_delta_deg=float(np.degrees(np.arccos(np.clip(cos.min(),-1,1)))))
    return out, stats

if __name__ == '__main__':
    src = inputs()
    data, stats = compose(src)
    if '--build' in sys.argv:
        with G0.open('xb') as fp:
            np.savez_compressed(fp,**data)
        with (D/'source.json').open('x',encoding='utf8') as fp:
            json.dump(dict(inputs=INPUTS,sha256=sha(G0),stats=stats),fp,indent=2)
    with np.load(G0,allow_pickle=False) as packed:
        assert set(packed.files)==set(data)
        for key, arr in data.items():
            assert np.array_equal(arr,packed[key]),key
    print(sha(G0),json.dumps(stats,indent=2))
