"""Verify the results and frozen dependencies in place. No solver calls."""
from pathlib import Path
import sys,hashlib,json,subprocess,csv,os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
if not __debug__:raise RuntimeError('enable assertions')
def obj(s):return json.loads((P/s).read_bytes())
def tab(s):
 with (P/s).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
files={}
def check(p,h):
 p=p.resolve()
 if p not in files:
  with p.open('rb')as f:files[p]=hashlib.file_digest(f,'sha256').hexdigest()
 assert files[p]==h,p
def refs(d,parent=ROOT):
 for path,h in d.items():
  if path.startswith('PhysicsResearch/E3.1/'):f=P/path[len('PhysicsResearch/E3.1/'):]
  elif path.startswith(('V49/','V48/','PhysicsResearch/')):f=ROOT/path
  else:f=parent/path
  check(f,h)
def main():
 state=obj('boundary/results/state.json');refs(state['sha256']);check(P/'boundary/boundary.py',state['script_sha256'])
 refs(obj('check/summary/sources.json'),P/'check')
 for f in ['profile_sources','phase_sources']:refs(obj('check/summary/'+f+'.json'),P)
 count=0;mid=0;frames=0
 for c,n in [('seat',125),('rise',181)]:
  base=obj(f'baseline/{c}.json')
  refs(base['refs']);assert base['ok'] and base['frames']==n
  assert all(x['payload_identical'] for x in base['checks'].values())
  q=obj(f'check/{c}_precision.json');refs(q['sha256'])
  orig=np.fromfile(ROOT/f'V49/Motion/Clips/{c}.bin','<f4').reshape(n,156,7)
  for tag in ['A','C','C1']:
   stem=c+'_'+tag
   target=c+'_'+('C1' if tag=='C1' else 'C')
   f=P/'pack'/(target+'.npz')
   pack=obj('pack/'+target+'.json')
   check(f,pack['sha']);check(P/f'ik/{target}.npz',pack['ik'])
   assert pack['plane_change_mm']==pack['contact_change']==0
   if tag!='A':
    with np.load(f)as z,np.load(P/f'ik/{stem}.npz')as sol:
     assert np.array_equal(z['anim_orig'],orig)
     assert np.array_equal(z['anim'],sol['anim'])and np.array_equal(z['frames'],np.arange(1,n+1))
     fix=list(range(37))+[63]+list(range(90,156))
     assert np.array_equal(z['anim'][:,fix],orig[:,fix])
   s=obj('check/'+stem+'/summary.json');refs(s['sha256'])
   for k in ['reference_hands','reference_risk']:
    assert s[k]['failures']==0
    count+=s[k]['fields']
   assert len(tab('check/'+stem+'/hands.csv'))==n*2
   assert len(tab('check/'+stem+'/risk.csv'))==len(tab('check/'+stem+'/seams.csv'))==n
   m=obj('moves/'+stem+'/summary.json')
   assert m['source']==pack['sha'] and m['midpoint_sides']==(n-1)*2
   if tag=='C1':
    mid+=m['midpoint_sides']//2;frames+=n
    t=next(r for r in tab('check/summary/totals.csv')if r['clip']==c and r['stage']==tag)
    print(stem,'inside frames',t['union_gt0'],'distal intersections',t['distal_pairs_sum'],'midpoint inside',m['all']['inside_frames'])
 assert count==60564 and mid==304 and frames==306
 print(count,'historical values,',len(files),'distinct SHA-256 checks incl.',sum(f.is_relative_to(ROOT/'V49')for f in files),'V49 files')
 if '--numeric' not in sys.argv:
  subprocess.run([sys.executable,'-B','-X','utf8',str(P/'visual/verify_view.py')],cwd=P,check=True)
 print('Evidence integrity verified. No production approval implied.')
if __name__=='__main__':main()
