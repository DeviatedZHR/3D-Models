"""Matched edge sets for V52.16. Local strain proxy, not stress or forces.
Samples the evaluated 170-frame movie, not rest or F171 standalone poses.
"""
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parents[1];U=D/'Temp'
fold_ids=[142,137,143,138,160,475,476,477,479,354,2497,352,355,347,356,350,358,357]
def length(x):return np.sqrt((x*x).sum(-1))
def rnd(x):return round(float(x),5)
def groups(d,native=False):
 lab=d['ids'][d['part']];first={str(n):int(np.flatnonzero(lab==n)[0]) for n in d['ids']}
 f=d['f'];e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
 if native:e=np.unique(np.sort(d['edge'],axis=1),axis=0)
 p=d['v'][1];e=e[length(p[e[:,1]]-p[e[:,0]])>2]
 label=lab[e[:,0]];x,y,z=p[e].mean(1).T;x=abs(x)
 cloth=np.isin(label,'0937 0938 0939 0940 0943 0974 Dress'.split())
 sleeves=np.isin(label,['0938','0939'])
 coat=label=='0940'
 ax=(x>=100)&(x<=160)&(abs(y)<=55)&(z>=1180)&(z<=1280)
 shoulder=(x>=70)&(x<=200)&(z>=1150)&(z<1390)
 cap=(x>=100)&(x<=205)&(z>1250)&(z<=1360)
 fold=coat&np.isin(e,np.array(fold_ids)+first['0940']).any(1)
 ix=dict(upper=cloth&shoulder,axilla=cloth&ax,coatAxilla=coat&ax,sleeveAxilla=sleeves&ax,
         fold18=fold,skinAxilla=(label=='0972')&ax,skinShoulder=(label=='0972')&shoulder,
         sleeveCap=sleeves&cap,collar=label=='0937')
 return {n:e[m] for n,m in ix.items()},lab,first
def measure(p,e,lab,first):
 ids,rev=np.unique(e.ravel(),return_inverse=True)
 a,b=rev.reshape(-1,2).T;q=p[1:171,ids,:].astype('d')
 lens=length(q[:,b]-q[:,a]);ratio=lens/lens[0]
 assert np.isfinite(ratio).all()
 gt=(ratio>2).sum(1);p95=np.percentile(ratio,95,axis=1);mx=ratio.max(1)
 def detail(i):
  j=ratio[:,i].argmax();t=lab[e[i,0]];node=e[i]-first[t]
  return dict(frame=int(j+1),part=str(t),ends=node.tolist(),initial_mm=rnd(lens[0,i]),peak_mm=rnd(lens[j,i]),multiplier=rnd(ratio[j,i]))
 return dict(n=len(e),peak_p95=rnd(p95.max()),peak_p95_frame=int(p95.argmax()+1),
             peak_over2=int(gt.max()),peak_over2_frame=int(gt.argmax()+1) if gt.max() else None,
             peak_over2_pct=rnd(gt.max()*100/len(e)),mean_over2_pct=rnd(gt.mean()*100/len(e)),
             edges_over2=int((ratio.max(0)>2).sum()),frames_over2=int((gt>0).sum()),
             worst=[detail(i)for i in np.argsort(-ratio.max(0))[:5]],
             frames=[[int(i+1),int(g),rnd(h),rnd(m)] for i,(g,h,m)in enumerate(zip(gt,p95,mx))])
def main():
 d=dict(np.load(U/'C0.npz'));sets,lab,first=groups(d)
 native,_,_=groups(d,True)
 common={n:np.ones(len(e),bool)for n,e in native.items()}
 for k in ['C0','C1','C2','C3']:
  p=np.load(U/f'film{k}.npy',mmap_mode='r')[1]
  for n,e in native.items():common[n]&=length(p[e[:,0]]-p[e[:,1]])>2
 native={n:e[common[n]] for n,e in native.items()}
 desc=dict(method='Fixed C0 triangulation and C0 F1 window masks, unique undirected edges >2 mm at C0 F1. Each trial edge divided by its own F1 length. Per-frame P95 across edges. Includes internal triangle diagonals. Peak ties use first frame.',
           frames=['frame','edges over 2x','p95 ratio','maximum ratio'],
           regions_mm=dict(upper='70<=|X|<=200, 1150<=Z<1390',axilla='100<=|X|<=160, |Y|<=55, 1180<=Z<=1280',sleeveCap='100<=|X|<=205, 1250<Z<=1360',fold18='0940 edges incident to at least one adjusted fold vertex',collar='whole 0937',skinShoulder='0972 same window as upper'),
           fold18_vertices=fold_ids)
 desc['native']='Actual fixed Blender mesh edges, no inferred triangle diagonals, >2 mm in all four F1 datasets, same C0 midpoint filters. Each trial normalized by its own F1 length.'
 out={'method':desc,'native':{}}
 for k in ['C0','C1','C2','C3']:
  with np.load(U/(k+'.npz')) as dk:
   assert all(np.array_equal(d[n],dk[n]) for n in ['ids','part','edge'])
   p=np.load(U/f'film{k}.npy',mmap_mode='r')
   assert p.shape==(171,len(lab),3) and np.max(abs(p[dk['frames']]-dk['v']))<.001
   out[k]={n:measure(p,e,lab,first) for n,e in sets.items()}
   out['native'][k]={n:measure(p,e,lab,first) for n,e in native.items()}
   for n,r in out['native'][k].items():
    print(k,n,r['n'],r['peak_p95'],r['peak_p95_frame'],r['peak_over2'],r['peak_over2_frame'],r['mean_over2_pct'],r['worst'][0])
 (D/'Audit'/'stretch.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()
