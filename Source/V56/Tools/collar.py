from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
# Test both mirrored halves of the same pattern on the development set.
import itertools
a=get('0937');a.modifiers[-1].show_viewport=False
sample(354)
r=np.array([v.vector for v in evaluate(a).data.attributes['U1_seamrest'].data])
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2*t)
sign=np.sign(r[:,0]);ab=r.copy();ab[:,0]=np.abs(ab[:,0])
zone=smooth((1.55-np.linalg.norm((ab-[.142,-.04,1.36])/[.033,.036,.032],axis=1))/.92)
v,t=surface('0937');t=t[r[t,0].max(1)>.084]
used,t=np.unique(t.ravel(),return_inverse=True);t=t.reshape(-1,3)
vec=np.array(list(itertools.product(range(-2,6),range(-4,4),range(0,6))))*.001
cost=[np.zeros(len(vec),dtype=int) for _ in range(3)];freq=[p.copy() for p in cost]
for f in [870,875,886,890,897,900,905,912,917,919,924,928,931,936,941,943,947,948,952,955,960,965,987,1017,1039,1062,1087,1094,1101,1112,1117,1133,1140,1160,1175,1195,1206,1210,1241,1256,1260,1270,1300]:
 sample(f);b=surface('0972')[0]
 dz=b[64,2]-b[1279,2];gain=zone
 v=surface('0937')[0][used]
 u,j=surface('0938');j=j[u[j,2].max(1)>1.21]
 U=bvh(u,j)

 x=0 if f<966 else 1 if f<1062 else 2
 counts=np.array([len(bvh(v+gain[used,None]*d,t).overlap(U)) for d in vec])
 cost[x]+=counts;freq[x]+=counts>0
 print(f,round(dz*1000,2),counts[0],counts.min(),sum(counts==0),counts[np.linalg.norm(vec,axis=1).argmin()],flush=True)
q=np.sum(cost,0)
idx=np.argsort(q+np.linalg.norm(vec,axis=1)*100)
print([(np.round(vec[k]*1000).astype(int).tolist(),[int(p[k]) for p in cost]) for k in idx[:14]])
