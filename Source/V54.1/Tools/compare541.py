import sys,json
from pathlib import Path
R0=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R0.parent/'V53.16/Tools'))
from cutmesh16 import geo,stretch,np
def measure(tag):
 if tag in ('D','X'):
  return json.loads((R0.parent/'V53.16/Audit'/f'cuts16{tag}.json').read_text('utf8'))['strain'][tag+'coat']
 f=np.load(R0/'Temp'/f'{tag}_coat.npz')
 return stretch({tag:geo(f['p'],f['f'])},[tag],range(172))[tag]
m={k:measure(k)for k in ['A1','B1','D','X']}
for tag in m:print(tag,len(m[tag]),[m[tag][str(j)]for j in [37,130,160,165]])
x={'source':'F171 neutral external jacket. Front triangle centroids |x|<97 mm, y<−73 mm and 1150<z<1320 mm. Filter edge length >1 mm. F171 reference face area >0.0001 mm². Comparable region sampled by same geometric rule irrespective of panel design. D and X from V53.16 reference motion geometry.','columns':['edge_count','p95','max','area_pct_any_gt1.2'],'frames':m}
(R0/'Audit/reference541.json').write_text(json.dumps(x,ensure_ascii=False),'utf8')

