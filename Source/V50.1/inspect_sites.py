from readout import *
sys.path.insert(0,str(R.parent/'3D角色网页/轻量预览'))
from review_geometry import pixel,body_distance
for k,f,loc in [('guide',7,[367,346,279]),('guide',38,[346,367,236,240]),('legacy',749,[346,367]),('overhead',26,[236,240,279,346,367])]:
 a=old(k,f);r,b=at(k,f)
 print(k,f)
 if f==7:
  F=np.vstack([I,extra[972]['faces']+len(xyz)])
  n=np.r_[owner[I[:,0]],np.full(len(extra[972]['faces']),972)]
  for res in pixel(np.r_[a['oldraw'],a['oldraw972']],F,n,b,r,180,0,[[310.5,358.5],[544.5,360.5]]):
   for rr in res[:4]:
    ob=rr[0]; h=np.array(rr[-1])-(len(xyz)if ob==972 else sel(ob).start)
    print(ob, h, rr[1],(xyz[sel(ob)][h]*1000).round(1) if ob==940 else '')
 for ix in loc:
  j=sel(943).start+ix;p=xyz[j];sg=1 if p[0]>0 else -1
  q=a['oldraw'][j];y=a['oldraw972']
  dep,face,wn=body_distance(q,y[extra[972]['faces']])
  near=extra[972]['faces'][face];g=extra[972]
  def rel(x):return np.rint((x-q)@r[3]*1000).astype(int)
  print(ix,'d',dep,wn, 'to',rel(y[near].mean(0)),'rest',np.round(g['pos'][near].mean(0)*1000).astype(int),'reg',g['region'][near], 'options',[(z,rel(r[z]@(p-bind[z])+b[z]).tolist())for z in ([3,36,37,62,58]if sg>0 else [3,63,64,89,85])])
 print('edges')
 for j in [938,939]:
  e=edges(tris(j));g=xyz[sel(j)];h=a['oldraw'][sel(j)];t=length(h[e[:,0]]-h[e[:,1]])/length(g[e[:,0]]-g[e[:,1]])
  print(j,[(list(map(int,e[i])),round(t[i],2))for i in t.argsort()[-3:]])
