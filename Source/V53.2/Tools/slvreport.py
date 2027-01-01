"""Verify R0 / R1 sleeve stretch and the sleeve silhouette using the final exports only."""
from pathlib import Path
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TMP = ROOT / "Temp"
Z = np.arange(1250, 1094, -5)


def rnd(x):
    return round(float(x), 5)


def outline(triangles, side):
    """Orthographic triangle sections measured outward from the sagittal plane."""
    sign = 1. if side == 'L' else -1.
    start = triangles.reshape(-1, 3)
    end = triangles[:, [1, 2, 0]].reshape(-1, 3)
    values = []
    for z in Z:
        cut = (start[:, 2] > z) != (end[:, 2] > z)
        a, b = start[cut], end[cut]
        x = sign * (a[:, 0] + (z - a[:, 2]) * (b[:, 0] - a[:, 0]) / (b[:, 2] - a[:, 2]))
        assert len(x) and np.isfinite(x).all() and x.max() > 0, (side, z)
        values.append(round(float(x.max()), 3))
    x = np.asarray(values)
    curvature = abs(np.diff(x, n=2))
    return dict(outer_mm=values, reverse_steps=int((np.diff(x) < 0).sum()),
                mean_abs_second_diff=rnd(curvature.mean()), max_abs_second_diff=rnd(curvature.max()))


def reference(k):
    """Pick the largest connected lateral Cloth1 piece on each side of the reference."""
    with np.load(TMP / ('refs' + k + '.npz')) as data:
        frames, xyz, faces, part = (data[t] for t in ('frames', 'v', 'f', 'part'))
    v = xyz[frames.tolist().index(1)].astype('d')
    rest = xyz[frames.tolist().index(0)]
    cloth = faces[(part[faces] == 10).all(axis=1)]
    centres = v[cloth].mean(axis=1)
    out = {}
    for side, sign in [('L', 1), ('R', -1)]:
        x = centres[:, 0] * sign
        z = centres[:, 2]
        ff = cloth[(x > 80) & (z > 990) & (z < 1330)]
        _, rev = np.unique(np.round(rest[ff].reshape(-1, 3), 3), axis=0, return_inverse=True)
        triangles = rev.reshape(-1, 3)
        parent = np.arange(int(rev.max()) + 1)
        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for a, b, c in triangles:
            pa = root(a)
            parent[root(b)] = pa
            parent[root(c)] = pa
        labels = np.array([root(a) for a in triangles[:, 0]])
        sleeve = ff[labels == np.bincount(labels).argmax()]
        out[side] = outline(v[sleeve], side)
    return out


def measures(k):
    with np.load(TMP / (k + '.npz')) as data:
        tag = data['ids'][data['part']]
        faces, edges = data['f'], data['edge']
        p = np.load(TMP / ('film' + k + '.npy'), mmap_mode='r')
        assert p.shape == (171, len(tag), 3)
        assert abs(p[data['frames']] - data['v']).max() < .001
    with np.load(TMP / ('natural' + k + '.npz')) as data:
        q = data['v'][0]
    out = {}
    for n, side in [('0938', 'L'), ('0939', 'R')]:
        ids = np.flatnonzero(tag == n)
        assert np.all(np.diff(ids) == 1)
        e = edges[tag[edges[:, 0]] == n] - ids[0]
        assert e.min() >= 0 and e.max() < len(ids)
        f = faces[tag[faces[:, 0]] == n]
        v = p[1:, ids].astype('d')
        lengths = np.linalg.norm(v[:, e[:, 0]] - v[:, e[:, 1]], axis=2)
        valid = lengths[0] > 2
        ratio = lengths[:, valid] / lengths[0, valid]
        assert np.isfinite(ratio).all()
        j, i = np.unravel_index(ratio.argmax(), ratio.shape)
        rec = out[side] = outline(q[f], side)
        rec.update(valid=int(valid.sum()), events=int((ratio > 2).sum()), peak=rnd(ratio[j, i]),
                   frame=int(j + 1), edge=e[valid][i].tolist(), max_p95=rnd(np.percentile(ratio, 95, axis=1).max()))
        if side == 'L':
            idx = np.flatnonzero((np.sort(e, axis=1) == [945, 1147]).all(axis=1))
            assert len(idx) == 1
            track = lengths[:, idx[0]]
            rec.update(tracked=dict(edge=[945, 1147], F001_mm=rnd(track[0]), F137_mm=rnd(track[136]),
                                    ratio=rnd(track[136] / track[0]), peak=rnd(track.max() / track[0])))
    return out


def main():
    result = dict(
        method='F001 through F170. All native sleeve edges whose own F001 length exceeds 2 mm. '
               'Count one event per edge per frame above twice the F001 length. The F171 main-sleeve '
               'outer radius is sampled from Z1250 to Z1095 in 5 mm downward steps and rounded to '
               '0.001 mm before measuring absolute second differences at interior samples. For each '
               'F001 standing reference, select the largest Cloth1 component lateral to 80 mm in the '
               '990–1330 mm band by triangle centres, welding at rest to 0.001 mm. The second '
               'difference reports slope changes, not physical stress.',
        z_mm=Z.tolist(),
        source_sha=hashlib.sha256((ROOT / 'Tools' / 'sleeve532.py').read_bytes()).hexdigest(),
        models={k: measures(k) for k in ('R0', 'R1')})
    for k in ('D', 'X'):
        result['models'][k] = reference(k)
    for k, rows in result['models'].items():
        for side, rec in rows.items():
            print(k, side, rec.get('peak'), rec.get('events'), rec['mean_abs_second_diff'], rec.get('tracked'))
    (ROOT / 'Audit' / 'slv532.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf8')


if __name__ == '__main__':
    main()

