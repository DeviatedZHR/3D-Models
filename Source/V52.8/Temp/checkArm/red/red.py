import numpy as np,json
from pathlib import Path
folder=Path(__file__).resolve().parent
q=folder.parents[2]/"Tools"/'section528.py'
exec('def cut('+q.read_text(encoding='utf8').split('def cut(')[1].split('def probe(')[0])
red=np.array([[363,326],[390,344],[425,364],[455,385],[487,406],[522,429],[546,450],[562,467],[579,496],[594,521],[611,548],[623,568],[637,599],[648,625],[656,657],[664,689],[672,714],[672,803],[661,842]])
redZ=(1400-(red[:,1]-145.2)/4.5)[::-1]
redD=((red[:,0]-83)/4.5)[::-1]
Q=np.load(folder/'raw.npz')
ps={k:Q[k] for k in Q}
cen={k:cut(v,0,0.) for k,v in ps.items()}
klist=['body','inner','lapel','coat','seat','metal','ring','crown','sash','silk','beam','stud','pin']
def sample(z):
 d0=np.interp(z,redZ,redD,left=np.nan,right=np.nan)
 a={k:depths(cen[k],2,z) for k in klist};w={k: (max(b) if k in ['body','inner'] else min(b)) if b else np.nan for k,b in a.items()}
 return dict(z=z,target=d0,body=w['body'],inner=w['inner'],add_body=d0-w['body'],add_dress=d0-w['inner'],**{k+'_gap':w[k]-d0 for k in klist[2:]})
if __name__=='__main__':
 print('center',sample(1323).keys())
 for z in [1363.24,1360,1350,1340,1330,1325,1323,1320,1316,1314,1310,1300,1290,1280,1277,1260,1248]:
  print(' '.join('%.2f'%v if np.isfinite(v) else '-' for v in sample(z).values()))
 data=[sample(z) for z in np.arange(1246.,1359.6,.1)]
 for k in sample(1314):
  a=np.array([r[k] for r in data])
  if np.isfinite(a).any():print(k,np.nanmin(a),data[np.nanargmin(a)]['z'],np.nanmax(a),data[np.nanargmax(a)]['z'])

