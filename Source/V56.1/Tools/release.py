"""Read already generated measurements and require the same final candidate throughout."""
from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parents[1]
def read(name):return json.loads((p/'Audit'/(name+'.json')).read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
blend=p/'Blender/基石少女-V56.1-R1.blend'
h=sha(blend)
assert read('build-R1')['sha256']==h
ident=read('identity-R1')
assert ident['checks_ok'] and ident['files_sha256']['R1']==h
assert ident['files_sha256']['Q1']==sha(p.parent/'V56/Blender/基石少女-V56-Q1.blend')
r=read('inertia-'+blend.stem)
assert r['sha256']==h and max(x['max_hem_change_mm']for x in r['comparison'])<.001
samples={}
for tag,n in [('legacyR1',1021),('R1',548),('T9',576),('T710',96),('historyR1',145),('historyQ1',145)]:
 j=read('check-'+tag);s=j['summary']
 source=read('build-'+tag)['sha256'] if tag.startswith('T') else ident['files_sha256']['Q1'] if tag.endswith('Q1') else h
 assert j['sha256']==source and n==j['n'] and len(j['pairs'])==307
 d=samples[tag]=dict(n=n,step=j['step'],pairs=len(j['pairs']),anchors=s['anchors'],contact_frames={k:sum(bool(x[k])for x in j['frames'])for k in ('hits','seam','inner')},union=sum(bool(x['hits'] or x['inner'] or x['seam'])for x in j['frames']))
 if not tag.startswith('history'):
  assert not d['union'] and not s['airborne'] and j['step']==1
  assert s['anchors']=={'0938':[33,33],'0939':[35,35],'0940':[97,97]}
  d['max_median_sole_shift_mm']=max(s[k]['slide'][1][0]for k in 'LR')
  assert d['max_median_sole_shift_mm']<.15
contact=lambda tag:{(r['f'],k)for r in read('check-'+tag)['frames']for group in ('hits','inner','seam')for k in r[group]}
new=sorted(contact('historyR1')-contact('historyQ1'))
assert not new,new
film=read('film-geometry')
assert h in film['signatures'] and not film['different'] and film['frames']==260
mov=read('video-R1')
assert mov['sha256']==sha(p/'Review'/mov['file']) and mov['frames']==260
for k,v in mov['stills'].items():assert v==sha(p/'Review'/k)
fixed=read('release-scripts')
for name in ['stride56','takes','xpbd','rig_physics','stance','cuff','seam','guard','overlap','charm','build']:
 k=name+'.py';assert sha(p/'Tools'/k)==fixed[k]
record=dict(source=ident['files_sha256']['Q1'],file=blend.name,sha256=h,checks=ident['checks'],camera_matched=ident['material_reference_camera'],samples=samples,additional_history_pairs=new,
 unique_checked_continuous=1021+548+576,notes='T710 repeats fresh1 for CLI replay. T9 is independent of R1 timeline. The first three T9 intervals were used for seam refinement. The last three are held out for gait. Archive checks every 6 frames are separate.',video=mov,physics_roundtrip=r['comparison'])
(p/'Audit/release.json').write_text(json.dumps(record,indent=1,ensure_ascii=False),'utf8')
print(record['sha256'],record['unique_checked_continuous'],samples['historyR1'])
