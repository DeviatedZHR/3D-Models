from pathlib import Path
import numpy as np,json,hashlib
R=Path(__file__).resolve().parents[1];U=R/'Audit';T=R/'Temp';D=R/'Delivery'
def read(key):return json.loads((U/(key+'.json')).read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
b=next((R/'Blender').glob('*.blend'));base=next((R.parent/'V54/Blender').glob('*.blend'))
h=sha(b);assert sha(base)=='634cb31902c344ea63502f41cc1f670e61913542f1947796b091bb557a91cecc'
assert len(read('B1')['frames'])==172 and not read('B1')['issues'] and read('lock541')['geometry_within_contact_tolerance']
ss=[read('B1sub'+str(i)) for i in range(4)]
rows=sorted([x for s in ss for x in s['rows']],key=lambda x:x['frame'])
assert all(q['sha']==h and len(q['issues'])==0 for q in ss)
assert np.array_equal([r['frame'] for r in rows],np.arange(1369)/8)
v=read('vis541')
assert v['total']==0 and len(v['angles'])==168 and len(v['rows'])==1369
t=T/('study_'+h[:10])
assert all(json.loads((t/f'{i}.visible').read_text())==j and i/8==j['frame'] for i,j in enumerate(v['rows']))
assert len(list(t.glob('*.visible')))==1369
assert all(read(q)['sha256']==h for q in ('yoke541formal','yoke541formalUpper','yoke541formalstats','cloth541density'))
assert read('collarSealing')['B1']['sha']==read('collarAnim')['sha']==h
p=read('pixel541')['rows'];assert len(p)==8
assert sum(k['visible'] for r in p if r['tag']=='B1' for k in r['pixels'].values())==0
assert len(read('cloth541final'))>=12
for k,a in read('cloth541atlas').items():
 if isinstance(a,dict) and 'nonpositive'in a:assert not (a['nonpositive']+a['out_of_bounds']+a['overlap'])
# NTFS metadata streams are updated by Library independently of the Blend stream.
# Compare against the logged SHA at save, log of the render, and output time.
stamp=T/'buildH.log';assert h in stamp.read_text('utf8')
import re
logged=[]
for log in ('extraH','patchH','picsH','filmH0','filmH1','filmH2'):
 source=(T/(log+'.log')).read_text('utf8')
 assert str(b) in source and 'Blender quit' in source
 logged+=re.findall(r"Saved: .*?[/\\](B1-.*?\.webp)'",source)
assert len(logged)==len(set(logged))==213,len(logged)
assert set(logged)==set(x.name for x in (R/'Review').glob('B1-*.webp'))
assert all((R/'Review'/x).stat().st_mtime>=stamp.stat().st_mtime for x in logged)
assert all(read(q)['sha256']==h for q in ('cloth541static','cloth541footprint','cloth541cuffframes','cloth541manifest','pixel541'))
assert read('cuffFormal')['hash']==h
for name in ('A1','B1','D','X'):
 for i in range(172):
  file=R/'Review'/f'{name}-m{i}.webp'
  assert file.stat().st_size>3000
  if name=='B1':assert file.stat().st_mtime>=stamp.stat().st_mtime
 for i in range(0,360,45):assert (R/'Review'/f'{name}-v{i}.webp').stat().st_size>3000
summary={'b1':h,'a1':sha(base),'frames':172,'samples':1369,'hood_max_seam_mm':max(r['hood_gap_mm']for r in rows),'ring_skin_hits':sum(sum(r['ring_'+k]for k in ('0845','0846','0847'))for r in rows),'collision_flags':0,'occlusion_flags':0,'rays':v['rays'],'directions':len(v['angles']),'lapel_78_views':sum(read('collarSealing')['B1']['views'].values()),'skirt_exact':read('lock541')['full_motion_all_lines_match'],'max_tracked_delta_mm':read('lock541')['max_tracked_delta_mm'],'waist_delta_mm':read('lock541')['dif']['waist']['peak_mm'],'cuff_xyz_error_mm':{k:max(r[k+'_gap_mm']for r in rows) for k in ('0941','0942')},'coincident_seam_epsilon_mm':0.0005,'reference_motion':'retargeted','motion_images':688,'turntable_images':32}
print(summary);(U/'readback541.json').write_text(json.dumps(summary,indent=2))
