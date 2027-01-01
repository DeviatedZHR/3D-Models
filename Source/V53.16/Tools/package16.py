from pathlib import Path
from hashlib import sha256
import json,zipfile,numpy as np
R=Path(__file__).resolve().parents[1];D=R/'Delivery';A=R/'Audit'
def digest(f):return sha256(f.read_bytes()).hexdigest()
def read(name):return json.loads((A/(name+'.json')).read_text('utf8'))
source=next((R/'Blender').glob('*.blend'))
h=digest(source);assert h=='188b7f92127bbe3bf1feb333398b29b6577a244e7e8e8ea3d5c1ab4dc19288ad'
prior=next((R.parent/'V53.15/Blender').glob('*.blend'))
assert digest(prior)=='6fd8b1ce579834748e738320d56b0b54a109c6181985354d33c84c47dae778ac'
a=[read('D1sub'+str(i))for i in range(3)]
assert all(x['sha']==h and not x['issues']for x in a)
rows=sorted(sum([x['rows']for x in a],[]),key=lambda x:x['frame'])
stamps=[x['frame']for x in rows]
assert stamps==[i/8 for i in range(1369)]
ray=read('vis16')
assert ray['total']==0 and ray['rays']==sum(r['tested']for r in ray['rows'])==255849310
assert [r['frame']for r in ray['rows']]==stamps and not any(r['flags']for r in ray['rows'])
pixel=read('pixel16');assert pixel['sha256']==h
values=[r for r in pixel['rows'] if r['tag']=='D1']
assert len(values)==4 and all(all(m['visible']==0 for m in v['pixels'].values())for v in values)
assert len(read('D1')['frames'])==172 and not read('D1')['issues']
assert read('inner16')['sha']==read('side16')['source']==h
assert read('lock16')['locked_vertices_and_sampled_bones_match'] and read('lock16')['sit_rise_lengths_match']
uv=json.loads((R/'Bridge/uv16_D1.json').read_text('utf8'));assert uv['source_hash']==h and not any(uv[k]for k in ['overlap_pairs','missing_bake_uv','outside','flipped','degenerate'])
v54=json.loads((R.parent/'V54/Audit/verify.json').read_text('utf8'));assert v54['source']==h and v54['candidate']==digest(next((R.parent/'V54/Blender').glob('*.blend')))
assert len(list((R/'Mapping').glob('*.glb')))==19
assert len(list(D.glob('0*.png')))==8
def archive(name,paths):
 f=D/('基石少女-V53.16-'+name+'.zip')
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for p in paths:
   if p.is_file():z.write(p,str(p.relative_to(R)))
 with zipfile.ZipFile(f)as z:
  assert not z.testzip();print(name,len(z.namelist()),f.stat().st_size,flush=True)
archive('手机对照图',sorted(D.glob('0*.png')))
stats=dict(candidate=h,prior=digest(prior),V54_sample=v54['candidate'],frames=172,sample_count=len(rows),cast_rays=ray['rays'],reported_escapes=ray['total'],subframe_flags=0,upper_pixel_centres=0,residual_mm2=max(d['visible_mm2']for d in values),max_edge_jump_mm={k:float(abs(np.diff([r[k] for r in rows])).max())for k in ('edge1','edge2')},mcp_pairs=19,UV_bake='KS_Bake16',scope='D1 geometry baseline for A1 textile sample. Not a general guarantee for unsampled times or native motion. See 复核说明.md and Audit/lock16.json.',files={str(p.relative_to(R)):digest(p)for p in [source,*D.glob('*.png'),*D.glob('*.html'),*D.glob('*.pdf'),*D.glob('*手机*.zip'),*(R/'Mapping').glob('*.glb')]})
(R/'receipt.json').write_text(json.dumps(stats,indent=1,ensure_ascii=False),'utf8')
print(str(stats)[:590],flush=True)
archive('复核记录与MCP预览',[R/'复核说明.md',R/'receipt.json',*[p for p in A.glob('*') if p.stem not in ('pixel16trial','pixel16class')],*[p for p in (R/'Bridge').glob('*') if 'trial'not in p.name],*(R/'Mapping').glob('*.glb'),*[R/'Tools'/p for p in ('live16.py','pixel16.py','pixel16fit.py','inner16.py','inner16.npz','side16.py','side16.npz','sub16.py','occ16.py','lock16.py','closure16.py','b16.py','gl16.py','eval16.py','cutprobe16.py','cutmesh16.py','verify16.py')]])
