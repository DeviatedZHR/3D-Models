"""Read-only cache invalidation check for the verified V49 physics interface."""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEGACY_INPUTS = {
    'Model/Web/turn.json', 'Cache/Web/full-contact.gz', 'Cache/Web/turn-contact.gz',
    'Motion/Clips/full.gz', 'Motion/Clips/turn.gz',
}
LEGACY_CODE = {'Physics/engine/legacy48.py', 'Physics/engine/legacy_input.py'}
RIG = 'Rig/rig156.json'


def digest(path):
    if not path.is_file():
        return None
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read_object(path):
    return json.loads(path.read_bytes())


def audit(root, ids=None):
    report = read_object(root / 'Validation' / 'Physics' / 'recompute.json')
    if not (report.get('complete') and report.get('verified')):
        raise ValueError('Baseline must be complete and verified before reuse.')
    reference = read_object(root / 'Physics' / 'reference.json')
    clips = report['clips']
    available = {f.stem for f in (root / 'Motion/Clips').glob('*.bin') if f.is_file()}
    selected = ids or sorted(set(clips) | available)
    unknown = set(selected) - set(clips) - available
    if unknown:
        raise ValueError('No verified baseline for ' + ', '.join(sorted(unknown)))
    expected = {**report['inputs_sha256'], **report['solver_sha256'], RIG: reference['rig_sha256']}
    # props.json is a per-clip map. A change to one support plane should not
    # invalidate unrelated clips. All other shared solver inputs are pinned.
    expected.pop('Physics/props.json')
    changed = {name for name, h in expected.items() if digest(root / name) != h}
    try:
        props = read_object(root / 'Physics' / 'props.json')
        if not isinstance(props, dict):
            raise ValueError('props.json must be an object')
    except (FileNotFoundError, ValueError):
        props = None
    statuses = {}
    for clip in selected:
        if clip not in clips:
            statuses[clip] = {'current': False, 'frames': 0,
                              'reasons': {'new_motion': ['Motion/Clips/' + clip + '.bin']}}
            continue
        info = clips[clip]
        reasons = {}
        shared = changed if clip == 'legacy' else changed - LEGACY_INPUTS - LEGACY_CODE
        if shared:
            reasons['input_or_solver'] = sorted(shared)
        if clip != 'legacy' and (props is None or props.get(clip) != info['solve']['support_plane_m']):
            reasons['scene'] = ['Physics/props.json']
        motion = 'Motion/Clips/' + clip + '.bin'
        if digest(root / motion) != info['motion_sha256']:
            reasons['motion'] = [motion]
        altered = []
        for rel in info['output_sha256']:
            path = 'Cache/' + rel
            h = digest(root / path)
            if not h or h != report['references_sha256'][path] or h != reference['records'][rel]:
                altered.append(path)
        if altered:
            reasons['cache'] = altered
        statuses[clip] = {'current': not reasons, 'frames': info['frames'], 'reasons': reasons}
    changed_ids = [key for key in statuses if not statuses[key]['current']]
    return {'scope': 'physics inputs and cache only', 'tracks': len(statuses),
            'frames': sum(v['frames'] for v in statuses.values()),
            'current': not changed_ids, 'stale': changed_ids, 'clips': statuses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--clip', nargs='+', help='One or more IDs')
    group.add_argument('--all', action='store_true', help='All verified clips (default)')
    parser.add_argument('--json', action='store_true', help='Emit a machine-readable report')
    args = parser.parse_args()
    try:
        result = audit(ROOT, args.clip)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{result['tracks']} tracks, {result['frames']} frames, {len(result['stale'])} stale")
        for key in result['stale']:
            print(key, json.dumps(result['clips'][key]['reasons'], ensure_ascii=False))
    return int(not result['current'])


if __name__ == '__main__':
    sys.exit(main())
