"""Freeze held-out raw inputs separately from V39.6 code. Original clips remain immutable."""
import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v395';h=v/'arm/hold';q=p.parents[1]/'v385'
def sha(f):
 with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def main():
 paths=[q/'data/hold/Walk_Random_Speed_Transitions_Take_001.bvh',q/'B.blend',q/'retarget.py',q/'compose.py',v/'elbow.py',v/'hand/adapt.py',v/'pressure.py',v/'install.py',v/'samplecloth.py',v/'arm/adapt.py',v/'arm/compress.py',v/'lap/garments.py',h/'run.py',h/'extras.py',h/'extverify.py',p/'create_new.py',p/'source.ps1',p/'speed396.npz',p/'speed396.json',p/'final_speed396.blend']+[h/('final_'+n+'.blend')for n in ('turnleft','sit32','rise32','wavefull')]
 out={f.relative_to(p.parents[1]).as_posix():sha(f)for f in paths}
 info=json.loads((p/'speed396.json').read_text('utf8'))
 assert info['source_inclusive_start_zero_based']==3400 and info['source_inclusive_end_zero_based']==3760
 assert info['sha256']==sha(paths[0])
 prev={}
 for f in (q/'clips').glob('*.json'):
  clip=json.loads(f.read_text('utf8'))
  if clip.get('bvh')==paths[0].name:prev[f.name]=[clip['source_inclusive_start_zero_based'],clip['source_inclusive_end_zero_based']]
 assert prev and all(a>3760 or b<3400 for a,b in prev.values())
 with (p/'frozen.json').open('x',encoding='utf8')as f:json.dump(dict(data=out,previous=prev,source=paths[0].name,held=[3400,3760],native_dt=info['raw_dt'],fps=24,length=73),f,indent=1)
 print('frozen',len(paths),prev)
if __name__=='__main__':main()

