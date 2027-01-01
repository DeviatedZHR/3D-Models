"""Verify integrity of saved model and measurements from the same release."""
from pathlib import Path
import json,hashlib,sys
p=Path(__file__).resolve().parents[1]
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  for b in iter(lambda:r.read(2**20),b''):h.update(b)
 return h.hexdigest()
def read(k):return json.loads((p/'Audit'/(k+'.json')).read_bytes())
def save(k,d):(p/'Audit'/(k+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
model=p/'Blender/基石少女-V58-T1.blend';h=sha(model)
orig=sha(p.parent/'V57/Blender/基石少女-V57-S1.blend')
meta=read('build-T1');held=read('trial-D17')
assert h==meta['sha256'] and orig==meta['source']==held['source']
for k in ('chest','cap','yoke','strain','left'):
 assert held[k]==meta[k],k
for name,value in (meta['files']|held['files']).items():assert value==sha(p/('Tools/'+name+'.npz')),name
idn=read('identity-T1');assert idn['checks_ok'] and idn['files_sha256']['T1']==h and idn['files_sha256']['S1']==orig
a=read('film-geometry');assert a['source']==h and list(map(int,a['frames']))==list(range(3750,4015))+list(range(4279,4322))
out=dict(sha256=h,parent=orig,identity=idn['checks'],hair_and_eye_samples=len(idn['legacy_world_frames']),blocks={},motions=[])
pins=None;pair_names=None
for label,l,r in [('early',0,863),('q1',870,1890),('r1',1900,2447),('s1',2460,3739),('final',3750,4321),('D17',3750,4012)]:
 j=read('check-'+label);s=j['summary'];rows=j['frames']
 assert j['sha256']==(orig if label=='D17' else h) and j['step']==1 and j['fps']==24
 assert j.get('trial_on_base')==(label=='D17')
 assert [x['f']for x in rows]==list(range(l,r+1))
 if pins is None:pins=j['pin_map'];pair_names=j['pairs']
 assert j['pairs']==pair_names and len(set(pair_names))==307
 assert j['pin_map']==pins and sum(map(len,pins.values()))==165
 contact=sorted({x['f']for x in rows if any(x[k]for k in ['hits','inner','seam'])})
 hands=[x['f']for x in rows if x.get('hand_head')]
 worst=max(s['pin_max_mm'].values())
 print(label,len(rows),len(contact),len(hands),worst)
 out['blocks'][label]=dict(n=len(rows),start=l,end=r,contact_frames=contact,hand_to_head_frames=hands,pin_mm=worst)
 assert not contact and worst<.001
 if label in ('final','D17'):
  assert not hands
  for clip in (meta if label=='final' else held)['order']:
   seq=[x for x in rows if clip['start']<=x['f']<=clip['end']]
   peak_knee=max(x[side]['knee'] for side in 'LR' for x in seq)
   no_support=sum(not x['L']['contact'] and not x['R']['contact'] for x in seq)
   peak_shift=max(x[side].get('slide',0.)for x in seq[1:]for side in 'LR')
   f=clip['file']
   yaw=max(abs(b['yaw_deg']-a0['yaw_deg'])*24 for a0,b in zip(seq,seq[1:]))
   d={**clip,'n':len(seq),'mode':label,'peak_knee_deg':peak_knee,'unsupported_frames':no_support,
      'max_median_shared_sole_shift_mm':peak_shift,'peak_yaw_rate_deg_s':round(yaw,3),
      'net_yaw_deg':seq[-1]['yaw_deg']-seq[0]['yaw_deg'],
      'high_point_relative_to_hair_mm':{k:max(x['fingers_mm'][k]for x in seq)for k in 'LR'},
      'max_local_edge_lengths_mm':{k:max(x['span_mm'][k]for x in seq)for k in seq[0]['span_mm']}}
   print(f,d['n'],d['peak_yaw_rate_deg_s'],peak_knee,no_support,peak_shift,d['high_point_relative_to_hair_mm'])
   out['motions'].append(d)
out['total_checked']=sum(c['n'] for c in out['blocks'].values())
assert out['total_checked']==4548
out['new_checked']=sum(c['n'] for c in out['motions'])
assert out['new_checked']==835
out['set_of_307_plus_hand_head']=True
length=read('lengths')
assert length['source']==h and length['unit']=='mm'
assert sorted(map(int,length['off']))==list(range(3930,4015))+list(range(4279,4322))
for start,key in [('4279','0940/54-953'),('3930','0943/98-99')]:
 q=length['clips'][start][key]
 assert length['edge'][key] and q['on_peak'][1]<q['off_peak'][1]
 assert abs(length['verified'][str(q['on_peak'][0])][key]-q['on_peak'][1])<.003
out['control_test']={k:length[k]for k in ('unit','control','evaluated_at_3930','edge','clips')}
out['scripts']={f.name:sha(f)for f in sorted((p/'Tools').glob('*.py'))}
save('geometry',out)
if '--geometry' not in sys.argv:
 mov=read('video')
 assert sha(p/'Review'/mov['file'])==mov['sha256'] and mov['frames']==308 and mov['fps']==24
 assert [s['frame'] for s in read('sources-film')]==list(map(int,a['frames']))
 out['checked_render_geometry']={'object_count':len(a['objects']),'frames':len(a['frames']),'pre_final':sum(s['source']!=h for s in read('sources-film'))}
 for f in read('sources-film'):
  assert f['geometry']==a['frames'][str(f['frame'])]
 out['stills']={f.name:sha(f)for f in sorted((p/'Review').glob('*.png'))}
 assert len(out['stills'])==5
 out['video']=mov
 save('release',out)
