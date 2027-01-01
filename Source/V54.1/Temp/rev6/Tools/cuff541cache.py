from pathlib import Path
import sys,time,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent));from base541 import *
s,o=load541('B1',out);T=ROOT541/'Temp'
ids='0935 0936 0938 0939 0941 0942 0955 0956'.split();D={}
for i in [171,37,130,*[j for j in range(172) if j not in (171,37,130)]]:
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 for k in ids:
  v,t=b16.geom(o[k],dg)
  if i==171:
   D[k+'f']=t
   D[k]=np.zeros((172,*v.shape),'f')
  D[k][i]=v
 if i in (171,37,130,0,60,120):
  print(i,flush=True)
  for s1,s2,s3 in [('0938','0941','0935'),('0939','0942','0936')]:
   tris={k:b16.tree(D[k][i],D[k+'f'])for k in (s1,s2,s3)}
   print(s1,'sx',len(b16.hits(tris[s1],tris[s2])),'sw',len(b16.hits(tris[s1],tris[s3])),'xw',len(b16.hits(tris[s2],tris[s3])),flush=True)
D['sha']=hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(T/'cuffCache.npz',**D)
