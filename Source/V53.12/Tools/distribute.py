from projection import *
ee=np.vstack([k.edges(d['0t'+k0]) for k0 in ['Dress','0940']])
ee=ee[rest[ee,2].mean(1)<1080];r0=L(rest[ee[:,0]]-rest[ee[:,1]])
print(r0.min(),flush=True)
X0=np.load(T/'drape2.npy')
for f in frames:d[str(f)+'p'][:N]+=off(X0,f)
focus=range(154,164)
def test(X):
 for n in ['Dress','0940']:
  tri=d['0t'+n];x,y,z=rest[tri].mean(1).T;tri=tri[(z>845)&(z<1075)&(abs(x)<245)]
  a,b,c=rest[tri].transpose(1,0,2);area=L(np.cross(b-a,c-a));area[area<1]=0
  ed=np.roll(tri,1,axis=1)
  ell=L(rest[tri]-rest[ed]);out=[]
  for f in [157,158,159,160,161,162]:
   v=d[str(f)+'p'].copy();v[:N]+=off(X-X0,f);new=L(v[tri]-v[ed])
   out.append(area[((new>1.2*ell)&(ell>1)).any(1)].sum()/area.sum())
  print(n,np.round(out,4),flush=True)
history=[]
def eq(X,active):
 pos=lambda f:d[str(f)+'p'][:N]+off(X-X0,f)
 U=[];S=[]
 a,b=ee.T;R=rest[ee].mean(1);x,y,z=R.T
 for f in focus:
  p=pos(f);r=d[str(f)+'p']
  diff=p[a]-p[b];l=L(diff);n=-diff/l[:,None];rt=l/r0
  base=-np.sum(n*(r[a]-r[b]),axis=1)
  selected=(rt>1.395);target=np.maximum(np.where(r0<1,1.405,1.44),L(r[a]-r[b])/r0)
  history.append(np.column_stack([np.full(len(a),f),a,b,n,base-r0*target])[selected])
  if f not in (157,160,162):continue
  fr=L(r[a]-r[b])/r0
  soft=np.where(fr<1.26,.76,2.4)
  sel=(fr>1.15)&(fr<1.31)&(z>849)&(z<1068)&(r0>1.4)
  U.append(np.column_stack([np.full(len(a),f),a,b,n,base-r0*1.174])[sel]);S.extend((soft[sel]*(1 if f==160 else 2.2)).tolist())
 nh=np.unique(np.vstack(history),axis=0);U.append(nh);S.extend([.004]*len(nh))
 U.append(active);S.extend([0.]*len(active))
 m,b=rows(np.vstack(U));m=m[:,9*nz:].tocsr();m.eliminate_zeros()
 return m,b,np.array(S)
active=np.empty((0,7));X=X0.copy()
test(X)
for it in range(9):
 M,y,soft=eq(X,active)
 delta=project(M.indptr,M.indices,M.data,y,soft,350,0,M.shape[1]).reshape(nz,3)[mapping[:nz]]
 scale=step(rest[:nz,2],814,845)*step(rest[:nz,2],1092,1060)
 X=X0.copy();X[-1,:nz]+=delta*scale[:,None]
 print(it,'delta',L(delta).max(),np.percentile(L(delta),95),flush=True);test(X)
 np.save(T/f'tight{it}.npy',X)
 h=get(X);print('hits',len(h),h[:1],flush=True)
 if not len(h) and it>=3:break
 if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
