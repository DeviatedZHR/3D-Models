from probe import *
a=np.concatenate([np.arange(sel(k).start,sel(k).stop) for k in K])
p,h,m=np.unique(xyz[a],axis=0,return_index=True,return_inverse=True)
inv=np.full(len(xyz),-1);inv[a]=m
e=border(inv[np.vstack([tris(k)+sel(k).start for k in K])])
adj={}
for x,y in e:
 adj.setdefault(x,[]).append(y)
 adj.setdefault(y,[]).append(x)
def printid(x):
 u=a[h[x]]
 for k in K:
  if sel(k).start<=u<sel(k).stop:return f'{k}:{u-sel(k).start}'
for k,j in [(938,4),(939,868)]:
 u=inv[sel(k).start+j]
 q=[u];vis=set()
 while q and len(vis)<60:
  x=q.pop(0)
  if x in vis:continue
  vis.add(x)
  print(printid(x),(p[x]*1000).round(1),[printid(y)for y in adj[x]])
  q.extend(adj[x])
