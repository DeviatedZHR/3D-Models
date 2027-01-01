"""Cross-check saved artifacts, preserve initial out-of-sample results independently of reruns."""
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[1]
audit=base/'Audit'
def load(k):return json.loads((audit/(k+'.json')).read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(k):return load('check-'+k)
main=check('Q1');before=check('T90');identity=load('identity-Q1')
assert identity['checks_ok'] and digest(base/'Blender'/main['file'])==identity['files_sha256']['Q1']==main['sha256']
assert identity['files_sha256']['P1']==digest(base.parent/'V55.6/Blender/基石少女-V55.6-P1.blend')
assert all(digest(base/'Tools'/k)==v for k,v in load('freeze-release').items())
film=load('video-Q1')
assert digest(base/'Review'/film['file'])==film['sha256'] and film['frames']==557
assert all(digest(base/'Review'/k)==v for k,v in film['stills'].items())
assert main['frames'][:557]==check('preview')['frames']
def legs(j):
 return [sum(bool({'Dress/LegL','Dress/LegR'}&r['hits'].keys()) for r in j['frames'][k:k+96]) for k in (0,96,192)]
def summary(j):
 assert j['step']==1 and len(j['pairs'])==303
 s=j['summary']
 return dict(frames=len(j['frames']),distinct_frames_with_hits=sum(bool(f['hits']) for f in j['frames']),hits={k:v['n'] for k,v in s['hits'].items()},anchor_ranges=s['anchors'],seams={k:v['n']for k,v in s['seam'].items()},inside_cuffs={k:v['n']for k,v in s['inner'].items()},airborne=s['airborne'],support_peak_mm=max(s[k]['slide_max'][1][0]for k in 'LR'))
m=dict(blend_sha256=main['sha256'],video_sha256=film['sha256'],parent_sha256=identity['files_sha256']['P1'],motion=load('build-Q1')['order'],contact_pairs=len(main['pairs']),base_leg_frames=legs(before),new_leg_frames=legs(main),original=identity['checks'],preview_records_equal=True,summary=summary(main),placement_mm=[load('heading-'+k)['max_mm'] for k in ['T90','Q1']],trial_order={'T11':'First stress set 4 clips, adjusted before inclusion in Q1','T17':'Three more unseen windows before retest','T19':'Three more unseen windows before retest','T301-303':'Final three windows, before updating waist allowance','T23':'Repeat T301-303','T24':'First two walks of T11 and three intervals from T17, release importer','T25':'Repeat T19'},runs={k:summary(check(k))for k in ('T11','T17','T19','T301','T302','T303','T23','T24','T25')})
(audit/'release.json').write_text(json.dumps(m,indent=2,ensure_ascii=False),'utf8')
print('Release',m['summary'])
for n,r in m['runs'].items():print(n,r['distinct_frames_with_hits'],r['frames'])
