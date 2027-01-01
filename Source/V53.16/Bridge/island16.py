import numpy as np
def intersects(t,pair):
 a,b=pair
 def sat(p,q):
  e=np.roll(p,-1,axis=1)-p
  d=q[:,None]-p[:,:,None]
  ax=(e[:,:,None,0]*d[:,:,:,1]-e[:,:,None,1]*d[:,:,:,0])
  return (ax.max(2)>1.e-15).all(1)
 return sat(t[a],t[b])&sat(t[b],t[a])

def pairs(t):
 n=384
 lo=(t.min(1)*n).astype('i')
 hi=(t.max(1)*n).astype('i')
 num=hi-lo+1
 lengths=num[:,0]*num[:,1]
 ids=np.repeat(np.arange(len(t)),lengths)
 head=lengths.cumsum()-lengths
 off=np.arange(len(ids))-head[ids]
 b=lo[ids,0]+off%num[ids,0]+n*(lo[ids,1]+off//num[ids,0])
 order=np.argsort(b);s=b[order];orig=ids[order]
 bins=np.bincount(s);cnt=bins*(bins-1)//2
 start=bins.cumsum()-bins
 candidates=int(cnt.sum())
 print('bins',len(b),int(bins.max()),candidates,flush=True)
 # Enumerate pairs within each touched tile. A pair is evaluated only at the first shared tile.
 g=np.repeat(np.arange(len(cnt)),cnt)
 rank=np.arange(len(g))-(cnt.cumsum()-cnt)[g]
 i=((np.sqrt(rank*8.+1.)+1)*.5).astype(int)
 j=rank-i*(i-1)//2
 x=orig[start[g]+i];y=orig[start[g]+j]
 take=(np.maximum(lo[x,0],lo[y,0])+n*np.maximum(lo[x,1],lo[y,1])==g)
 x=x[take];y=y[take]
 xx=t.min(1);yy=t.max(1)
 take=(np.minimum(yy[x],yy[y])>np.maximum(xx[x],xx[y])).all(1)
 x,y=x[take],y[take]
 results=[]
 for k in range(0,len(x),20000):
  p=np.array([x[k:k+20000],y[k:k+20000]])
  results.append(p[:,intersects(t,p)])
 return np.concatenate(results,1) if results else np.empty((2,0),int)
def remove_overlap(objs,shapes,key):
 pts=[];tris=[];fi=[];starts=[];grid=[];loc=[];a=b=0
 for ob in objs:
  me=ob.data;k=key(ob);me.calc_loop_triangles()
  lp=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',lp.ravel())
  pi=np.empty(len(lp),'i');me.loop_triangles.foreach_get('polygon_index',pi)
  ls=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',ls)
  grid.append((k,a,b));starts.append(ls+a)
  fi.append(pi+b);pts.append(shapes[k]);tris.append(lp+a)
  a+=len(me.loops);b+=len(me.polygons)
 starts=np.r_[np.concatenate(starts),a]
 alluv=np.vstack(pts).astype('d');tr=np.vstack(tris);face=np.concatenate(fi)
 uv=alluv[tr]
 q=pairs(uv);a,b=face[q]
 graph={}
 for i,j in zip(a,b):
  graph.setdefault(i,set()).add(j);graph.setdefault(j,set()).add(i)
 chosen=[]
 # Degree-first vertex cover keeps the largest possible continuous region in the indexed islands.
 for i in sorted(graph,key=lambda x:(-len(graph[x]),x)):
  if graph[i]:
   chosen.append(i)
   for j in list(graph[i]):graph[j].discard(i)
 if not chosen:return 0
 shapes2={}
 for i in chosen:
  v=alluv[starts[i]:starts[i+1]]
  v-=v.min(0)
  if v[:,1].max()>v[:,0].max():v[:]=np.c_[v[:,1],v[:,0].max()-v[:,0]]
  shapes2[i]=v
 pad=.00070
 x=y=height=0.
 for i,v in sorted(shapes2.items(),key=lambda item:-item[1][:,1].max()):
  w,h=v.max(0)+2*pad
  if x+w>1:x=0;y+=height;height=0
  v+=np.array([x+pad,1+y+pad]);x+=w;height=max(height,h)
 alluv/=1.+y+height
 print('repair',len(a),len(chosen),1.+y+height,flush=True)
 for k,off,_ in grid:shapes[k][:]=alluv[off:off+len(shapes[k])]
 return len(chosen)
