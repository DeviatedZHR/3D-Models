"""Matched local transform comparisons at former F1 and F37."""
from raster10 import *
cases={}
for k in ['A0','A1','A2','A3']:
 d=load(k);v=d['v'];ids=d['ids'][d['part']];orig=np.load(U/('fixed'+k+'.npz'))
 fixed=orig['v'];n=d['names'].tolist();p=d['joints'][0]
 metrics={}
 j=lambda a:p[n.index(a)]
 for a,b in [('shoulderR','shoulderL'),('shoulderL','elbowL'),('elbowL','wristL'),('wristL','fingerL'),('hipR','hipL'),('hipL','kneeL'),('kneeL','ankleL')]:
  metrics[a+'_'+b]=float(round(norm(j(a)-j(b)),2))
 metrics['hipZ']=float(round(j('hipL')[2],2))
 print(k,metrics)
 dtest=dict(d);dtest.update(v=fixed,frames=np.array([1,37]))
 # Use frame 1 as the neutral denominator in both comparisons.
 dtest.update(v=np.stack([fixed[0],fixed[0],fixed[1]]),frames=np.array([0,1,37]))
 control=statistics(dtest,k)
 cases[k]=dict(bones=metrics,raw=control,wrists=np.round(orig['joints'][:,2],3).tolist())
 ff=d['f']
 for idx,f in enumerate([1,37]):
  save(render(fixed[idx],ff,0,2070,790,940,(0,0,945),'clay'),f'{k}-same{f}',94)
  save(render(v[[1,4][idx]],ff,0,2070,790,940,(0,0,945),'clay'),f'{k}-solved{f}',94)
 # Extra two views of the body with the sleeves removed for actual joint comparison.
 for ix,f in [(0,0),(6,120),(7,130),(8,140),(9,150),(10,160)]:
  ctr=(0,0,945);fbody=filt(d,['0972','0973','0010','0538','0539','0422','0423'])
  save(render(v[ix],fbody,0 if f==0 else 68,2070,790,940,ctr,'body'),f'{k}-bare{f}',91)
(D/'Audit/controlled.json').write_text(json.dumps(cases,indent=1),'utf8')
