import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
Y=[np.load(p/'trial.npz')[str(i)] for i in range(len(X))]
res=audit(Y,F)
for (i,j),d in res.items():
 if i==0:continue
 for u,r in d:
  a,z=F[i][u],F[j][r]
  print(i,j,u,r,a,z,Y[i][a].mean(0).round(1),Y[j][z].mean(0).round(1))
