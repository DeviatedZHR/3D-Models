from pathlib import Path
import numpy as np,sys,os
R=Path(__file__).resolve().parents[1];U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
from ctx538 import *
ns=['0940','0938','0939','0943','0937']
ang=np.deg2rad(39.)
T=np.array([[np.cos(ang),np.sin(ang),0.],[0.,0.,-1.],[np.sin(ang),-np.cos(ang),0]])
def proj(p):return (p-[0,-60,1270])@T.T*848/770+[424,327,0]
def openedge(b):
 E=np.vstack([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);u,idx,l=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
 return E[idx[l==1]]

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
sys.path.insert(0,str(Path(__file__).parent))
import seamtest as seam539,json,time
R9=seam539.R9;U9=R9/'Temp'
sc,oo,src=begin(p8,'W1')
seam539.apply(sc,oo,src)
p=np.load(R9.parent/'V53.8/Temp/W1_coat.npz')['p'];_,ii,ids=np.unique(p[0],axis=0,return_index=True,return_inverse=True);ids=ids.ravel()
def run(f):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 P,F,idx=indexed(oo['0940'],dg);v,t=geom(oo['0940'],dg)
 dist=lambda x:float(np.linalg.norm(x-x[ii[ids]],axis=1).max())
 tri=tree(v,t)
 K=selfcheck(tri,t)
 if len(K):
  l,h=t[K[:,0]],t[K[:,1]];K=K[np.linalg.norm(v[l[:,:,None]]-v[h[:,None,:]],axis=3).min((1,2))>.0005]
 cuts={n:len(hits(tri,tree(*geom(oo[n],dg))))for n in ['0972','Dress','0958','Cascade']}
 q,g=geom(oo['0943'],dg)
 sv,sf=geom(oo['0939'],dg);st=tree(sv,sf)
 delta=lambda x,y:round(float(np.linalg.norm(x-y)),5)
 joins=[len(selfcheck(st,sf)),len(hits(st,tree(*geom(oo['0972'],dg)))),len(hits(st,tree(*geom(oo['0954'],dg))))]
 return [f,dist(p[f]),dist(P),len(v),*joins,int(len(sv)!=1088),len(K),*cuts.values(),len(hits(tree(q,g),tree(*geom(oo['0972'],dg))))]
start=time.time()
rows=[]
for f in [37,35,36,28,33,0,130,163,171]+[i for i in range(172)if i not in [37,35,36,28,33,0,130,163,171]]:
 r=run(f);rows.append(r)
 if f in (0,37,35,36,28,33,130,171)or f%20==0 or any(r[4:])or r[2]>.001:print(r,round(time.time()-start,2),flush=True)
(R9/'Audit/seam539expand.json').write_text(json.dumps({'fields':['frame','before_max_split_mm','after_max_split_mm','coat_vertices','sleeve_self','sleeve_body','sleeve_trim','sleeve_variation','self','body','dress','badge','side','gusset_body'],'rows':sorted(rows)}))

