"""Same mesh-edge IDs for a second comparison, independent of variant-specific body landmarks."""
from raster11 import *
import csv
qs=[load(k) for k in ['A0','A3','B1','B2','B3']]
assert all(np.array_equal(qs[0]['f'],q['f']) and np.array_equal(qs[0]['labels'],q['labels'])for q in qs)
j={}
with (D/'Audit/common.csv').open('w',encoding='utf-8-sig',newline='')as fp:
 w=csv.writer(fp)
 w.writerow(['方案','分区','帧号','共同边数','超过两倍的边数','比例 %','长度比第95百分位','最大比值'])
 for a,parts in [('上衣侧区',['0937','0938','0939','0940','0943','0974','Dress']),('腰裙',clothlist('A0'))]:
  edges=lines(filt(qs[0],parts));x,y,z=qs[0]['v'][1,edges].mean(axis=1).T
  valid=(abs(x)>=70)&(abs(x)<=200)&(z>=1150)&(z<1390)if a=='上衣侧区'else(z>=680)&(z<1070)&(abs(x)<=240)
  for q in qs:valid&=edge_ratio(q['v'][1],edges)>2
  edges=edges[valid];j[a]={}
  for i,q in enumerate(qs):
   k=['A0','A3','B1','B2','B3'][i];j[a][k]={};r=edge_ratio(q['v'][1],edges)
   for f,p in zip(q['frames'],q['v']):
    ratio=edge_ratio(p,edges)/r
    row=[len(edges),int((ratio>2).sum()),round(float(100*(ratio>2).mean()),3),round(float(np.percentile(ratio,95)),4),round(float(ratio.max()),4)]
    w.writerow([k,a,f]+row);j[a][k][int(f)]=row
   print(a,k,j[a][k][37 if a=='上衣侧区'else 160])
(D/'Audit/common.json').write_text(json.dumps(j,ensure_ascii=False,indent=1),'utf8')
