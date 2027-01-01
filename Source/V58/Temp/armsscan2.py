from pathlib import Path
import json
base=Path(__file__).resolve().parents[1]
src=(base/'Tools/arms58.py').read_text('utf8').split('if __name__')[0]
src=src.replace('  sh=axis(0,-sign*(.115*high+.33*(clav[:,2]-clav[0,2])+.109*smooth((upper[:,2]-.20)/.55)+.045*tuck),0)', '  sh=axis(0,-sign*(.115*high+.33*(clav[:,2]-clav[0,2])+.109*smooth((upper[:,2]-.20)/.55)+.045*tuck)*pGain,0)')
src=src.replace('  rollU=aa(upper,elbow_tw)','  elbow_tw=elbow_tw*tGain;rollU=aa(upper,elbow_tw)')
src=src.replace('  upper=unit(blur(up*mirror,.64))','  up[:,1]=minimum(up[:,1],.065-forward*smooth((up[:,2]+.34)/.95),.03);up[:,0]=maximum(up[:,0],.42+(extra-.42)*smooth((up[:,2]+.27)/.86),.035);upper=unit(blur(up*mirror,.64))')
exec(src)
if not 'grid' in globals():grid=[(p,t,a,b) for p in (1,.6,.34)for t in (1,.57)for a,b in ((0,.42),(.35,.42),(.40,.56))]
samples=[17,35,47,53,95,99,101,114]
data=[];m=[]
for pGain,tGain,forward,extra in grid:
 p=[]
 for f in sorted((base/'Tools').glob('arms-*.bvh')):
  q,d=transfer(f);p.append(q)
 data.append({k:np.concatenate([x[k]for x in p])[samples]for k in p[0]})
 m.append([pGain,tGain,forward,extra])
np.savez_compressed(base/'Temp/armsscan2.npz',**{k:np.concatenate([x[k] for x in data]) for k in data[0]})
(base/'Temp/armsscan2.json').write_text(json.dumps([samples,m]),'utf8')
