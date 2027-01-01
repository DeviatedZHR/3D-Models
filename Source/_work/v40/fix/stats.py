import numpy as np, json
from pathlib import Path
p=Path(__file__).resolve().parent
D,F=[json.loads((p/(k+'.json')).read_text(encoding='utf8'))['frames']for k in ('E','F')]
groups={**{k:[k]for k in list(next(iter(D.values())).keys()) if k not in ['J','parts','wristL','wristR']},'hands':['handL','handR'],'sleeves':['longL','longR'],'cuffs':['cuffL','cuffR'],'white':['whiteL','whiteR'],'hands+cuffs':['handL','handR','cuffL','cuffR'],'hardware':['trim','clasp','vertical']}
h=max(map(int,F));print('N',len(F))
def select(x,lo,hi):
 r=[v for k,v in x.items()if lo<=int(k)<=min(hi,h)]
 agg={s:[sum(sum(q[k]for k in ks)>0 for q in r),sum(sum(q[k]for k in ks)for q in r)]for s,ks in groups.items()}
 for s in 'LR':
  b=np.asarray([v['wrist'+s]for v in r])
  agg['tips'+s]=[int((b[:,1]>0).sum()),int(b[:,1].sum())]if b.size else [0,0]
 return agg
spans={'all':(701,1276),'wave':(719,784),'bow':(813,883),'sit':(895,930),'hold':(965,1021),'rise':(1055,1090),'release':(1079,1088),'walk':(1092,1246)}
r={}
for name,(u,w) in spans.items():
 a,b=select(D,u,w),select(F,u,w)
 r[name]={k:[a[k],b[k]]for k in a}
 if name=='all':print(r[name])
 if name=='walk':print(r[name])
kf={k:{'E':D[k],'F':F[k]}for k in map(str,[750,844,915,928,1000,1058,1065,1079,1082,1085,1088,1130,1192])if k in F}
for t,vals in kf.items():
 print(t,[sum(v[k]for k in g)for g in (('handL','handR'),('cuffL','cuffR'),('longL','longR'))for v in vals.values()])
jmax=np.array([np.linalg.norm(np.asarray(D[k]['J'])-v['J'],axis=-1)for k,v in F.items()]).max(0)
print('J MAX',jmax)
summary={'frames':len(F),'max_joint_displacement_mm':jmax.tolist(),'spans':spans,'stats':r,'key':kf}
(p/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
