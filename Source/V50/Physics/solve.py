"""Independent animation-to-body and garment solver. All cache writes go to a fresh destination."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMP = ROOT / 'Temp' / 'Physics'
CLIPS = ROOT / 'Motion' / 'Clips'
CACHE = ROOT / 'Cache'
BINDINGS = HERE / 'Anatomy'
MODEL = ROOT / 'Model' / 'Web'
PROPS = HERE / 'props.json'

# Keep JIT and Python caches out of the modules. One numerical thread per worker.
sys.dont_write_bytecode = True
for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMBA_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'
os.environ['NUMBA_CACHE_DIR'] = str(TEMP / 'JIT')
import numpy as np


def sha(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fingerprint(files):
    return {path.relative_to(ROOT).as_posix(): sha(path) for path in sorted(files)}


def read_track(path):
    frame_bytes = 156 * 7 * 4
    size = path.stat().st_size
    if size < 2 * frame_bytes or size % frame_bytes:
        raise ValueError(f'Expected at least two 156×7 f32 frames in {path.name}')
    a = np.fromfile(path, '<f4').reshape(-1, 156, 7)
    if not np.isfinite(a).all() or abs(np.linalg.norm(a[:, :, :4], axis=2) - 1).max() > .001:
        raise ValueError(f'Non-finite values or invalid rotation in {path.name}')
    return a


def products(clip):
    prefix = 'SolverOutput/' + clip + '-'
    suffixes = ['overlay'] if clip == 'legacy' else ['pose', 'collision', 'caps']
    return ['Anatomy/Delta/' + clip + '.npz'] + [prefix + s + '.gz' for s in suffixes]


def compare(actual, frozen):
    result = {'file_bytes_identical': sha(actual) == sha(frozen)}
    if actual.suffix == '.gz':
        # Includes packet headers, index sets, displacement integers and packed normals.
        with gzip.open(actual, 'rb') as a, gzip.open(frozen, 'rb') as b:
            content_a = hashlib.file_digest(a, 'sha256').hexdigest()
            content_b = hashlib.file_digest(b, 'sha256').hexdigest()
        result.update(payload_sha256=content_a, payload_identical=content_a == content_b)
    else:
        # Ignore ZIP timestamps. Compare the actual tensor shape, dtype and bytes.
        with np.load(actual, allow_pickle=False) as a, np.load(frozen, allow_pickle=False) as b:
            details = {}
            for key in sorted(set(a.files) | set(b.files)):
                info = details[key] = {'identical': False}
                if key not in a or key not in b:
                    continue
                x, y = a[key], b[key]
                info['shape'] = list(x.shape)
                info['dtype'] = x.dtype.str
                if x.shape == y.shape and x.dtype == y.dtype:
                    info['identical'] = x.tobytes() == y.tobytes()
                    if info['identical']:
                        info['max_abs_delta'] = 0.0
                    else:
                        info['max_abs_delta'] = float(np.max(abs(x.astype('d') - y), initial=0))
            result.update(arrays=details, payload_identical=all(i['identical'] for i in details.values()))
    return result


def run_clip(job):
    clip, track, dest, plane, verify = job
    start = time.monotonic()
    a = read_track(track)
    from engine import build, drive
    info = {'clip': clip, 'frames': len(a), 'fps': 24, 'motion_sha256': sha(track)}
    data = drive.body_delta(a)
    np.savez_compressed(dest / 'Anatomy' / 'Delta' / (clip + '.npz'), **data)
    del data
    garment = dest / 'SolverOutput'
    if clip == 'legacy':
        from engine import legacy48
        info['solve'] = legacy48.bake(a, garment)
    else:
        info['solve'] = build.bake(a, clip, garment, plane)
    info['seconds'] = round(time.monotonic() - start, 2)
    info['output_sha256'] = {rel: sha(dest / rel) for rel in products(clip)}
    if verify:
        checks = {rel: compare(dest / rel, CACHE / rel) for rel in products(clip)}
        info['comparison'] = checks
        info['matches'] = all(r['payload_identical'] for r in checks.values())
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--clip', nargs='+', metavar='ID', help='One or more motion IDs, e.g. seat back')
    choice.add_argument('--all', action='store_true', help='All .bin files in Motion/Clips')
    choice.add_argument('--motion', type=Path, help='An external 24 Hz F×156×7 float32 track')
    parser.add_argument('--verify', action='store_true', help='Test against Cache after solving')
    parser.add_argument('--output', type=Path, help='New result folder, never overwritten')
    parser.add_argument('--jobs', type=int, choices=(1, 2, 3, 4), default=1)
    parser.add_argument('--plane', type=float, help='Support plane Z in metres, -2 for no seat')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Use standard Python without optimization so topology checks stay active.')
    if args.motion:
        if args.motion.suffix != '.bin' or args.motion.stem == 'legacy':
            parser.error('Use a custom .bin filename other than legacy.bin')
        paths = {args.motion.stem: args.motion.resolve(strict=True)}
    else:
        ids = args.clip if args.clip else sorted(p.stem for p in CLIPS.glob('*.bin'))
        if len(ids) != len(set(ids)) or not ids:
            parser.error('Provide at least one distinct clip ID.')
        paths = {key: CLIPS / (key + '.bin') for key in ids}
    if any(not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_-]{0,63}', k) for k in paths):
        parser.error('Use a plain clip ID, not a path.')
    if args.plane is not None and (not math.isfinite(args.plane) or 'legacy' in paths):
        parser.error('A finite plane may only be specified on non-historical clips.')

    files = [ROOT/'Rig/seams50.json', ROOT/'Rig/ease50.npz', MODEL / 'character-static.glb.gz', MODEL / 'static-full.json',
             BINDINGS / 'body.npz', BINDINGS / 'shorts.npz', BINDINGS / 'rings.npz', PROPS]
    if 'legacy' in paths:
        files.extend([CLIPS / 'full.gz', CLIPS / 'turn.gz', MODEL / 'turn.json',
                      CACHE / 'Web' / 'full-contact.gz', CACHE / 'Web' / 'turn-contact.gz'])
    inputs = fingerprint(files)
    reference = json.loads((HERE / 'reference.json').read_bytes())['records'] if args.verify else {}
    checked = {}
    for key, p in paths.items():
        read_track(p)
        if args.verify:
            for rel in products(key):
                if not (CACHE / rel).is_file():
                    parser.error('Missing reference: ' + rel)
                checked['Cache/' + rel] = sha(CACHE / rel)
                if checked['Cache/' + rel] != reference.get(rel):
                    parser.error('Cache differs from the frozen reference: ' + rel)
    props = json.loads(PROPS.read_text('utf-8'))
    out = (args.output or (TEMP / datetime.now().strftime('run-%Y%m%d-%H%M%S-%f'))).resolve()
    if out.is_relative_to(ROOT) and not out.is_relative_to(ROOT / 'Temp') and not out.is_relative_to(ROOT / 'Validation'):
        parser.error('Within V49, use Temp/ or Validation/ for generated results.')
    out.mkdir(parents=True, exist_ok=False)
    (out / 'SolverOutput').mkdir()
    (out / 'Anatomy' / 'Delta').mkdir(parents=True)
    jobs = [(clip, path, out, args.plane if args.plane is not None else props.get(clip), args.verify)
            for clip, path in paths.items()]
    print(f'Writing {len(jobs)} clip(s) to {out}', flush=True)
    from scipy import __version__ as scipy_version
    from numba import __version__ as numba_version
    report = dict(versions={'python': sys.version.split()[0], 'numpy': np.__version__,
                            'scipy': scipy_version, 'numba': numba_version},
                  inputs_sha256=inputs, solver_sha256=fingerprint([Path(__file__).resolve(), *(HERE / 'engine').glob('*.py')]),
                  references_sha256=checked,
                  jobs=args.jobs, expected=list(paths), clips={}, complete=False)
    start = time.monotonic()

    def record(result):
        key = result['clip']
        state = ('MATCH' if result.get('matches') else 'DIFF') if args.verify else 'SOLVED'
        print(key, result['frames'], state, result['seconds'], 's', flush=True)
        report['clips'][key] = result
        report['frames'] = sum(o['frames'] for o in report['clips'].values())
        report['seconds'] = round(time.monotonic() - start, 2)
        report['complete'] = len(report['clips']) == len(paths)
        if args.verify:
            report['verified'] = report['complete'] and all(o['matches'] for o in report['clips'].values())
        (out / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')

    if args.jobs == 1:
        for job in jobs:
            record(run_clip(job))
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as workers:
            for done in as_completed([workers.submit(run_clip, job) for job in jobs]):
                record(done.result())
    return int(args.verify and not report['verified'])


if __name__ == '__main__':
    sys.exit(main())
