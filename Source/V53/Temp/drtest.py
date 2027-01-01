from pathlib import Path
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V52.16/Tools'));sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from core16 import *
rr.load(P);sc=next(i for i in B.scenes if i['trial']=='C3');ob=ids(sc);arm=rigof(sc);activate(sc,0)
sys.path.insert(0,str(Path(__file__).resolve().parent))
import drnew as rel,hits16 as ht,stretch16 as st
L=st.length
cloth=['0937','0938','0939','0940','0943','0974','Dress','0935','0936','0941','0942','Cascade','Middle','Turn']
def metric(pt,ref,f,lab,verbose=True):
 out={}
 x,y,z=ref[f].mean(1).T;x=abs(x)
 for n in (['all']+cloth if verbose else ['all','0940','Dress']):
  sel=(x>=50)&(x<=150)&(z>=1110)&(z<=1340)&(y<0)&(np.isin(lab[f[:,0]],cloth)if n=='all' else lab[f[:,0]]==n)
  if not sel.any():continue
  f1=f[sel];b=ref[f1];t=pt[f1];l=L(b-np.roll(b,1,axis=1))
  r=np.where(l>2,L(t-np.roll(t,1,axis=1))/np.maximum(.001,l),1.).max(1)
  a=L(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]))*.5
  a1=L(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))*.5
  out[n]=[round(float(a[r>=1.25].sum()/a.sum()*100),2),round(float(a1[r>=1.25].sum()/a1.sum()*100),2)]
  if verbose:print(n,sel.sum(),np.round([a.sum(),a1.sum(),a[r>=1.25].sum(),a1[r>=1.25].sum()],1),np.round(np.percentile(r,[25,50,75,95,100]),2))
 return out
base=dict(np.load(U/'C3.npz'));gg,lab,first=st.groups(base,True)
ht.parts={k:pair for k,pair in ht.parts.items() if '0940'in pair}
print(rel.apply(sc,ob),flush=True)
vs=np.load(U/'filmC3.npy',mmap_mode='r');fs=np.load(U/'trisC3.npy',mmap_mode='r')
indices=list(range(1,171));summary={}
nms=['0940']
contacts={}
def problematic(a,b):
 def tree(k):
  sl,h,t=ggg[k];q=np.asarray(pt[sl],dtype='d')*.001
  return (q,h,ht.BVHTree.FromPolygons(q.tolist(),t,all_triangles=True))
 p,x,t=tree(a);q,y,u=tree(b);i,j=np.array(t.overlap(u)).T
 if a==b:
  ok=i<j;i=i[ok];j=j[ok]
 mask=(((p[x[i],None,:]-q[y[j]][:,None,:,:])**2).sum(3).min((1,2))>4e-12)
 return np.unique(x[i[mask]]),np.unique(y[j[mask]])
for f in indices:
 activate(sc,f);pt=vs[f].copy();ff=fs[f].copy()
 for n in nms:
  m=rel.mesh(ob[n]);pt[lab==n]=rel.points(m)
  m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
  ff[lab[ff[:,0]]==n]=t+first[n]
 ggg=ht.faces(base,ff)
 c=ht.sample(pt,ggg);bad={k:t for k,t in c.items()if t}
 row=[]
 for k in ['upper','axilla','coatAxilla']:
  p,q=gg[k].T;r=L(pt[p]-pt[q])/L(vs[1,p]-vs[1,q])
  row.append('%.3f/%d/%.2f'%(np.percentile(r,95),int((r>2).sum()),r.max()))
 u=metric(pt,vs[1],ff,lab,False);before=metric(vs[f],vs[1],fs[f],lab,False)
 p,q=gg['coatAxilla'].T;ratio=L(pt[p]-pt[q])/L(vs[1,p]-vs[1,q])
 if f in [1,13,25,37,85] or bad or (ratio>2).any():print(f,u,before,row,bad,list(zip((p[ratio>2]-first['0940']).tolist(),(q[ratio>2]-first['0940']).tolist())),flush=True)
 summary[f]=dict(before=before,after=u,peak_axilla_ratio=float(ratio.max()),hits=bad)
 for k in bad:
  a,b=ht.parts[k].split('/')
  ids1,ids2=problematic(a,b)
  d=contacts.setdefault(k,dict(frames=[],parts={}))
  d['frames'].append(f)
  for n,ids in [(a,ids1),(b,ids2)]:
   d['parts'][n]=sorted(set(ids.tolist())|set(d['parts'].get(n,[])))
print(contacts,flush=True)
out=dict(scope="C3 + drape53 only, excludes other V53 changes. F1 triangle centroid |X|50 to 150, Y<0, Z1110 to 1340, edge length > 2 mm, ratio >= 1.25 within each F1-relative triangulated pose. Arrays show percentages weighted by [F1 area, evaluated area].",sha256=rr.sha(Path(rel.__file__)),source_sha=rr.sha(P),pairs=ht.parts,frames=summary)
(D.parent/'V53/Audit/drape53.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
(D.parent/'V53/Temp/drcontacts.json').write_text(json.dumps(contacts))
