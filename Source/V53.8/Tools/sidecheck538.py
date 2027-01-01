import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from side538 import *
def scan(tag):
 v=np.load(U/(tag+'.npy'),mmap_mode='r')[:,:len(lab)];a=np.load(U/(tag+'_coat.npz'));C,F=a['p'],a['f']
 result=[]
 for f in range(172):
  p=v[f,m];q=C[f];z=v[f,D]
  S=tree(p,g);L=S.overlap(tree(q,F[f]));A=S.overlap(tree(z,h))
  B=sum(i<j and not set(g[i]).intersection(g[j])for i,j in S.overlap(S))
  result.append([len(L),len(A),B])
 return result
if __name__=='__main__':
 reports={'fields':['Cascade_0940','Cascade_Dress','Cascade_self'],'W0':scan('W0'),'W1':scan('W1')}
 for t in ['W0','W1']:print(t,[ [i,x]for i,x in enumerate(reports[t]) if any(x)][:24],flush=True)
 (R/'Audit/side538.json').write_text(json.dumps(reports))
