"""Read final replay coordinates and frozen witnesses; no solver state. Signs are positive OUTSIDE."""
from base import *
from geometry import gap,intersections
import csv
F=D/'Frames';A=D/'Audit';A.mkdir(exist_ok=True)
def csvout(p,a):
 with p.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
patch=dict(np.load(D/'patch.npz'))
Q=xyz.copy()
for k in pieces:
 if 'P'+str(k)in patch:Q[sel(k)][patch['id'+str(k)]]=patch['P'+str(k)]
def splits(k):
 _,j,inv,n=np.unique(xyz[sel(k)],axis=0,return_inverse=True,return_index=True,return_counts=True)
 inv=inv.reshape(-1);return [(h,j[i])for h,i in enumerate(inv)if n[i]>1 and h!=j[i]]
split={k:np.array(splits(k)).T for k in pieces}
E={j:edges(tris(j))for j in [938,939]};z0=dict(np.load(R/'Rig/ease50.npz'));z1=dict(np.load(D/'Mapping/profile.npz'))
sides={};watched={938:[[151,154],[86,87],[115,128],[127,147]],939:[[855,858],[807,809],[792,796],[782,787]]}
for k in E:
 tag=str(k)+'_mm';ds=z0[tag]
 e=E[k];e=e[ds[e].min(1)<=112]
 ix=pairs[owner[pairs[:,0]]==k,0]-sel(k).start
 fixed=np.isin(e,ix).sum(1)
 sides[k]=(e,ix,ds<=112,fixed)
def stats():
 rows=[];track=[];edge=[];allseam=[];pts=[];prev={};ex=[]
 for file in sorted(F.glob('*.npz')):
  sample=file.stem;clip,num=sample.split('-');frame=int(num)
  vals=dict(np.load(file))
  for ver,px,rest in [('V50','old',xyz),('V50.1','',Q)]:
   for mode in ['raw','pose','final']:
    label=px+mode;v=vals[label].astype(float);B=vals[label+'972'].astype(float)
    common=dict(sample=sample,version=ver,stage=mode)
    seam=length(v[pairs[:,0]]-v[pairs[:,1]])*1000
    r=dict(**common,registered_mm=seam.max())
    for j in (974,975):
     h=extra[j]['anchors'];r[str(j)+'_anchor_mm']=length(vals[label+str(j)][h>=0]-v[h[h>=0]]).max()*1000
    for k,(i,j) in split.items():
     u=v[sel(k)];r['split'+str(k)]=length(u[i]-u[j]).max()*1000
    for k,i,j in [(940,657,661),(946,4,0)]:
     u=v[sel(k)];r[str(k)+'_example']=length(u[i]-u[j])*1000
    allseam.append(r)
    for k,(e,ix,zone,fixed)in sides.items():
     sl=sel(k);P=rest[sl];X=v[sl];rr=length(X[e[:,0]]-X[e[:,1]])*1000
     ratio=rr/(length(P[e[:,0]]-P[e[:,1]])*1000)
     g=gap(B,X);dg=g[:,0]
     intr=intersections(k,X,zone)
     key0=(clip,ver,mode,k);delta=None
     if key0 in prev and frame==prev[key0][0]+1:delta=abs(rr-prev[key0][1])
     prev[key0]=(frame,rr)
     item=dict(**common,panel=k,seam_gap_max_mm=seam[owner[pairs[:,0]]==k].max(),seam_body_min_mm=dg[ix].min(),worst_pin=ix[dg[ix].argmin()],pins_under_2mm=len(np.unique(X[ix[dg[ix]<-2]],axis=0)),root_body_min_mm=dg[zone].min(),root_under_2mm=(dg[zone]<-2).sum(),root_winding_ambiguous=(abs(g[zone,1])>1).sum(),root_edges=len(e),edge_max=ratio.max(),edge_min=ratio.min(),p95=np.percentile(ratio,95),over2=(ratio>2).sum(),max_jump_mm=None if delta is None else delta.max(),self_pairs_full=intr[0],self_total_mm=intr[1],longest_cross_mm=intr[2],worst_face_1=intr[3],worst_face_2=intr[4],self_pairs_root=intr[5])
     for c,t in enumerate(['free','one','both']):
      y=ratio[fixed==c];item[t+'_n']=len(y);item[t+'_min']=y.min();item[t+'_max']=y.max()
     rows.append(item)
     for i,j in watched[k]:
      dx=length(P[i]-P[j]);dy=length(X[i]-X[j])
      edge.append(dict(**common,panel=k,i=i,j=j,rest_mm=dx*1000,length_mm=dy*1000,ratio=dy/dx))
     for h in np.unique(ix):
      pts.append(dict(**common,panel=k,id=h,signed_mm=dg[h],winding=int(g[h,1]),face=int(g[h,2])))
    for k,no in [(943,[346,367,260,236,240]),(939,[830,834]),(946,[264,2330,96,1686,2004])]:
     g=gap(B,v[sel(k)][no])
     for n,h in enumerate(no):track.append(dict(**common,panel=k,id=h,signed_mm=g[n,0],winding=int(g[n,1]),face=int(g[n,2])))
    for k in [937,940,943,974]:
     xx=vals[label+'974']if k==974 else v[sel(k)]
     g=gap(B,xx);h=intersections(k,xx,np.ones(len(xx),bool))
     ex.append(dict(**common,panel=k,body_min_mm=g[:,0].min(),under2=(g[:,0]<-2).sum(),winding_ambiguous=(abs(g[:,1])>1).sum(),self_pairs=h[0],self_mm=h[1]))
  print(sample,flush=True)
 for name,val in zip(['sleeves','seams','edges','witness','pins','assembly'],[rows,allseam,edge,track,pts,ex]):csvout(A/(name+'.csv'),val)
if __name__=='__main__':stats()
