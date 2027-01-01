import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
from hit535 import tree,hits,selfcheck
def probe(sc,obs,frames):
 summary=[]
 for f in frames:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  a={n:geom(obs[n],dg)for n in '0972 0973 Dress 0940 0937 0938 0939 0943 Metal 0948 0949 0950'.split()}
  g={n:tree(*val)for n,val in a.items()};m={}
  rows={}
  for n in ['Dress','0940','0937','0938','0939','0973']:
   v,t=a[n];h=selfcheck(g[n],t)
   m['S'+n]=len(h)
   if len(h) and n=='0940':
    p,q=t[h[:,0]],t[h[:,1]];pairs=(np.linalg.norm(v[p[:,:,None]]-v[q[:,None,:]],axis=3).min((1,2))>.0005)
    rows[n]=np.c_[p[pairs],q[pairs]].tolist();m['R'+n]=sum(pairs)
  for x,y in [('0972',n)for n in a if n!='0972']+[('Dress',n) for n in ['0940','0973','0937','Metal','0948','0949','0950']]:
   h=hits(g[x],g[y])
   if len(h):
    m[x+'_'+y]=len(h)
    rows[x+'_'+y]=np.c_[a[x][1][h[:,0]],a[y][1][h[:,1]]].tolist()
  print('f',f,' '.join(str(n)+'='+str(v)for n,v in m.items() if v),flush=True)
  summary.append([f,rows])
  if f in [0,171,37,130,160,163]:
   np.savez(U6/('test%d.npz'%f),**{n:a[n][0]for n in a})
 dump6('probe.json',summary)
if __name__=='__main__':
 sc,t,obs=start();modify(sc,obs,extra='extra' in sys.argv)
 probe(sc,obs,[0,171,37,130,140,150,160,161,162,163,30,138,85])

