from detailstat import *
import seat13
out={}
for tag in ['Z1','A1']:
 data=np.load(R/f'Temp/{tag}seat13.npz')
 out[tag]=[]
 for j in range(158*8,161*8+1):
  pair=[data[str(j)+n] for n in ['Dress','0940']]
  a=np.minimum(*[floor(v,data[n])for v,n in zip(pair,['Dress','0940'])])
  heights=[float(x[:,2].min()-515)for x in pair]
  if j==160*8:assert np.allclose(np.load(R/f'Temp/seat{tag}.npy'),a,atol=.002)
  out[tag].append({'frame':j/8,'map':seat13.grid(tag,a),'areas':[(a<=h).sum()/400 for h in seat13.levels],'min':heights})
 print(tag,[(q['frame'],round(q['areas'][1],2))for q in out[tag] if q['areas'][1]])
(R/'Audit/seatframes.json').write_text(json.dumps(out))

