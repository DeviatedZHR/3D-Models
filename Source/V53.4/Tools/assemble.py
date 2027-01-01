from shell import *
import toes,contour
from quality import improve
from fair import refine,smooth
import trunk,legs_reflow as legs,palms,hips
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def body(q,G):
 v,t=trunk.patch(q,G)
 v,t=refine(q,v,t)
 return smooth(q,G,v,t),t
def assemble():
 P=q.copy();F=G.copy()
 tag=np.zeros(len(G),int)
 regions=['X1','肩口与躯干','腰胯','手掌与指根','腿部与双足']
 log=[]
 for k,func in enumerate([body,hips.patch,palms.patch,legs.patch],1):
  a,b=q.copy(),G.copy()
  v,t=func(a,b)
  assert np.array_equal(a,q) and np.array_equal(b,G)
  if k==4:v,t=toes.patch(q,G,v,t)
  if k==4:v=contour.contour(q,v,t)
  if k in (1,4):v=improve(q,v,t)
  t=np.array(t,int);u=t[t>=len(q)]-len(q)
  assert np.array_equal(np.unique(u),np.arange(len(v)))
  log.append(dict(name=regions[k],points=len(v),triangles=len(t)))
  if k==1:ns=trunk_count=len(v)
  F=np.vstack((F,np.where(t<len(q),t,t+(len(P)-len(q)))))
  P=np.vstack([P,v]);tag=np.r_[tag,np.full(len(t),k)]
 raw=np.unique(G);ff,idx,mp=weld(P,F,9);used=np.unique(ff)
 assert np.array_equal(P[ff],P[F])
 src=np.where(used<len(q),used,-1)
 p=P[used];f=np.searchsorted(used,ff)
 assert np.array_equal(p[f[:len(G)]],q[G])
 # Every matched half edge has the opposite direction on the neighboring face.
 a,b,c=p[f].transpose(1,0,2);na=np.cross(b-a,c-a);area=lens(na)*.5
 assert area.min()>1.e-7
 e,n,E=edges(f);orig=edges(f[:len(G)])[0]
 pairs=np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()]
 assert not len(n) and len(np.unique(pairs,axis=0))==len(pairs)
 edge,i,iv,fr=np.unique(np.sort(pairs,1),axis=0,return_index=True,return_inverse=True,return_counts=True)
 order=iv.ravel().argsort();h=(order[fr[iv.ravel()[order]]==2]//3).reshape(-1,2)
 angles=np.degrees(np.arccos(np.clip((unit(na[h[:,0]])*unit(na[h[:,1]])).sum(1),-1,1)))
 for j,d in enumerate(log,1):
  seam=(np.sort(tag[h],1)==[0,j]).all(1)
  d.update(join_edges=int(seam.sum()),bend_deg=np.round(np.percentile(angles[seam],[50,95,100]),3).tolist())
  print(d)
 C=coo_matrix((np.ones(len(E)),E.T),shape=(len(p),len(p)))
 nc,cc=connected_components(C,directed=False)
 l=loops(f);print('components',nc,np.bincount(cc),'loops',list(map(len,l)),'orig',len(orig))
 assert len(l)==1 and len(l[0])==20 and p[l[0],2].min()>1400
 old=(src>=0)
 print(len(raw),old.sum(),len(p),len(f),np.sum(area[tag>0]),'mm^2')
 print('bounds',p.min(0),p.max(0),'area',np.min(area[tag>0]))
 out=dict(old_points=int(old.sum()),source_points=len(raw),source_faces=len(G),old_open=len(orig),source_loops=len(loops(f[:len(G)])),points=len(p),triangles=len(f),edges=len(E),n_comp=nc,boundary=len(e),new_area_mm2=round(float(area[tag>0].sum()),2),nonmanifold_edges=len(n),euler=len(p)-len(E)+len(f),region=log)
 (ROOT/'Audit/geometry.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
 np.savez_compressed(ROOT/'Temp/result.npz',p=p,f=f,src=src,tag=tag,raw=raw,
   oldv=q[raw],oldf=np.searchsorted(raw,G),neck=l[0],uv=r['uv'][G.ravel()],vid=np.searchsorted(used,mp[raw]))
if __name__=='__main__':assemble()
