from probe import *
def weld(k):
 p=xyz[sel(k)]*1000
 q,idx,m=np.unique(p,axis=0,return_inverse=True,return_index=True)
 return q,idx,m
def loop(k):
 p,idx,m=weld(k)
 e=border(m[tris(k)])
 print(k,len(p),len(e))
 for j in np.unique(e):
  if (k not in [938,939] or p[j,2]<1190):continue
  a=[]
  for l in [937,940,943]:
   d,n=cKDTree(xyz[sel(l)]*1000).query(p[j]);a.append(f"{d:.1f}#{n}")
  print(idx[j],p[j].round(1),idx[e[(e==j).any(1)][e[(e==j).any(1)]!=j]],*a)
for k in [938,939]:
 p,idx,m=weld(k)
 r=cKDTree(xyz[sel(943)]).query(p/1000)[0]<1.e-7
 print(k,'pairs',r.sum(),idx[r])
 loop(k)
for i,j in [(937,943),(940,943)]:
 p,idx,m=weld(i)
 d,u=cKDTree(xyz[sel(j)]).query(p*.001)
 print(i,sum(d<1.e-7))

