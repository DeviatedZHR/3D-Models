from ctx536 import *
from metrics536 import fetch,cut
sources=fetch(R6,False)
output={}
for typ,z,limit in [('body',1250,125),('body',880,200),('body',760,190),('body',365,170),('body',300,175),('body',415,170),('dress',950,300),('coat',950,300),('dress',880,300),('coat',880,300)]:
 layers={}
 for key,d in sources.items():
  seg=cut(d[typ],z)
  pts=seg[np.abs(seg[:,:,0]).max(1)<limit];assert np.all(np.isfinite(pts))
  layers[key]=pts.reshape(-1,4).round(3).tolist()
 output[typ+str(z)]=layers
dump6('sections536.json',output)
