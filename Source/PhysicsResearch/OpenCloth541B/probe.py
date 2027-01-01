from pathlib import Path
import sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
a=m.read('motion');w=m.read('masks')
for k in ['0948','0950','flap']:
 d=m.read(k);v=d['p'];f=d['f'];t=f[-1]if f.ndim==3 else f
 counts=[];allhits=set()
 for i in range(172):
  t=m.frame(f,i);b=m.tree(v[i],t)
  for p,q in b.overlap(b):
   if p<q and not set(t[p])&set(t[q]):
    D=np.linalg.norm(v[i,t[p],None,:]-v[i,t[q]][None],axis=-1)
    counts.append(D.min());allhits.add((p,q))
 print(k,len(allhits),len(counts),np.percentile(counts,[0,50,90,100]),sum(x>.005 for x in counts))
x=m.read('in');y=m.read('short')
for i in range(130,150):
 v=x['p'][i]+w['in'][:,None]*a['hem'][i];u=y['p'][i]
 b=m.tree(v,x['f']);c=m.tree(u,y['f']);h=b.overlap(c)
 if h:
  idx=np.unique(x['f'][[j for j,k in h]])
  print(i,len(h),'rest',x['p'][-1,idx].min(0),x['p'][-1,idx].max(0),'w',w['in'][idx].mean(),a['hem'][i])