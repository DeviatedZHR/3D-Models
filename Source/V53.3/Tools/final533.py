from pathlib import Path
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1]
rd=lambda n:json.loads((r/'Audit'/(n+'.json')).read_bytes())
q=rd('guide533')
assert q['S0']['metrics']==q['S1']['metrics']
a=rd('check533');uv=rd('mat54')
assert a['sha256']==uv['sha256_source']
assert not any(a['scenes']['S1']['diff'][n] for n in ['topo','tri','materials','uv','weights'])
out=dict(method='F171. Horizontal projected width strictly between Z=1355 and Z=1418 mm. Includes 0937 0938 0939 0940. Excludes metal trim, hair and skin. Vertex sample for both sides.',sample='F171',guide_equal=True)
for k in ['S0','S1']:
 p=np.load(r/'Temp'/('natural'+k+'.npz'))['v'][0]
 d=np.load(r/'Temp'/(k+'.npz'))
 lab=d['ids'][d['part']]
 valid=np.isin(lab,['0937','0938','0939','0940'])&(p[:,2]>1355)&(p[:,2]<1418)
 x=p[valid,0];t=rd('stretch')['native'][k]
 out[k]=dict(extents=[float(x.min()),float(x.max())],span=float(np.ptp(x)),tight=[i[0]for i in t['upper']['frames'] if i[1]>0],skin=rd('shoulders')[k]['width'])
assert rd('hitsS0')['frames']==rd('hitsS1')['frames']
for b in r.joinpath('Blender').glob('*.blend'):
 assert hashlib.sha256(b.read_bytes()).hexdigest()==(uv if b.name.startswith('V54') else a)['sha256']
(r/'Audit'/'decision533.json').write_text(json.dumps(out,indent=1),'utf8')
print(out['S0'],out['S1'])
