"""Open the packaged work in a new Blender instance with startup scripts disabled."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
info=json.loads((base/'Audit'/('build-'+tag+'.json')).read_bytes())
assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
text=bpy.data.texts['W1 · 重新解算.py'];script=text.as_string()
assert not text.use_module and not bpy.context.preferences.filepaths.use_scripts_auto_execute
def active():
 ads=[o.animation_data for o in [ks,*list(bpy.data.node_groups)] if o.animation_data]
 return {t.as_pointer():st.action for ad in ads for t in ad.nla_tracks for st in t.strips if st.action and st.action.get('KS61_check')}
def signatures(a,b):
 return sorted(act['KS61_check'] for act in active().values() if list(act['KS61_range'])==[a,b])
def select(a,b):
 s.frame_preview_end=b;s.frame_preview_start=a;s.frame_preview_end=b;s.frame_set(a)
results={}
for a,b in [(4900,5235),(5400,5468),(5469,5545),(5546,5651)]:
 select(a,b)
 old=signatures(a,b);assert len(old)==11
 scope={};exec(script,scope)
 new=signatures(a,b)
 print(a,b,'identical',new==old,flush=True)
 assert len(active())==44 and new==old
 results[a]=dict(end=b,unchanged=old==new,n=len(old))
select(5400,5651)
try:exec(script,{})
except RuntimeError as err:assert '区间重叠' in str(err)
else:raise RuntimeError('accepted a hard cut')
assert len(active())==44
assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
(base/'Audit/replay.json').write_text(json.dumps(dict(source=info['sha256'],rebuild=results,refused_multi_clip=True),indent=1),'utf8')
