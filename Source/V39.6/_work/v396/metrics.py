from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).resolve().parent
x,y=[json.loads((p/('check'+q+'.json')).read_text('utf8'))for q in ('D','Final')]
assert x['digest']==y['digest']
t0=np.arange(701,1277)
spans={'all':[701,1276],'wave':[719,784],'bow':[813,883],'sit':[900,958],'steady':[965,1021],'rise':[1029,1075],'walk':[1092,1246],'a':[895,930],'b':[1055,1090],'focus':[1079,1088]}
zones={'leg':['LLeg','RLeg'],'inner':['LSafe','RSafe'],'both':['LLeg','RLeg','LSafe','RSafe'],'layers':['handCloth','cuff','long']}
keys=list(x['frames']['701']['pairs'])+list(zones)
def mag(x):return np.linalg.norm(x,axis=-1)
results={};figs={}
with (p/'rows.csv').open('w',encoding='utf-8-sig',newline='')as fp:
 w=csv.writer(fp);w.writerow(['version','frame',*keys,'length_front_mm','length_profile_mm','length_oblique_mm','wristL_delta_mm','wristR_delta_mm','torso_deg'])
 for tag,obj in [('D',x),('E',y)]:
  a=[obj['frames'][str(t)] for t in t0];j=np.array([r['J']for r in a])
  if tag=='D':base=j
  delta=mag(j-base);vec=j[:,21]-j[:,19];ang=np.degrees(np.arctan2(mag(vec[:,:2]),vec[:,2]))
  counters={k:np.array([sum(r['pairs'][i] for i in zones.get(k,[k]))for r in a])for k in keys}
  vis={k:np.array([np.sum([r['visible'].get(i,[0,0,0])for i in zones.get(k,[k])],axis=0)for r in a])for k in keys}
  for i,t in enumerate(t0):w.writerow([tag,t,*[v[i] for v in counters.values()],*vis['layers'][i].round(2),*delta[i,:2].round(3),round(ang[i],3)])
  figs[tag]=np.stack([counters['both'],counters['cuff'],counters['handCloth'],vis['layers'].mean(1),ang,delta[:,:2].max(1)]).round(2).tolist()
  for s,(lo,hi) in spans.items():
   idx=slice(lo-701,hi-700);r=results.setdefault(s,{})[tag]={};sub=j[idx];z=delta[idx]
   r['movement']=dict(wrist_max=sub[:,0,2].max(),gap=np.abs(sub[:,0,0]-sub[:,1,0]).mean(),lean=ang[idx].max(),ik=z[:,12:14].max(),body=z[:,18:].max(),wrist_mean=z[:,:2].mean(),wrist_p95=np.percentile(z[:,:2],95),wrist_peak=z[:,:2].max(),elbow=z[:,6:8].max(),rigid=max(max(o['rigid']) for o in a[idx]))
   for k in keys:
    b=counters[k][idx];v=vis[k][idx];q=max((max(r['depth'].get(z,0)for z in zones.get(k,[k])),f)for r,f in zip(a[idx],t0[idx]))
    r[k]=[int(np.count_nonzero(b)),int(b.sum()),round(float(v.mean()),3),int((v.max(1)>12).sum()),round(q[0],3),int(q[1])]
  for s in ['all','walk','wave','sit','rise','a','b','focus']:
   r=results[s][tag];print(tag,s, [round(float(k),3) for k in r['movement'].values()],r['both'],r['layers'])
  print(results['all'][tag])
(p/'measures.json').write_text(json.dumps(results,default=float,indent=1),'utf8')
(p/'trace.json').write_text(json.dumps(figs,separators=(',',':')),'utf8')
