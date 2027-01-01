import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
Y=[np.load(p/'trial.npz')[str(i)] for i in range(len(X))]
Y[3]=shape(X,params)[3]
Q=Y[3];V=pv(Q,F[3])
Q[np.isin(V,V[[0,1,2,3,5,6,7]])]+=[0,-2.3,-2.3]
Q[np.isin(V,V[[655,654,653,661,664,666,761,434,656]])]+=[-1.4,-1.4,0]
def combine(ids,step):
 start=np.cumsum([0]+[len(Y[i])for i in ids]);U=np.vstack([Y[i]for i in ids]);F.append(np.vstack([F[i]+j for i,j in zip(ids,start)]))
 new=load(len(F)-1,U)(step)
 F.pop()
 for i,z in enumerate(ids):Y[z]=new[start[i]:start[i+1]]
combine([3,6,12],1.58)
print('extra',check(Y))
for (i,j),d in audit(Y,F).items():
 if i==0:continue
 for u,r in d[:5]:
  a,z=F[i][u],F[j][r];print(i,j,u,r,a,z,Y[i][a].mean(0).round(1),Y[j][z].mean(0).round(1))
np.savez(p/'combo.npz',**{str(i):q for i,q in enumerate(Y)})
