from pathlib import Path
import sys,time,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent));from base541 import *
import cuff541
s,o=load541('B1',out);T=ROOT541/'Temp'
ids='0935 0936 0938 0939 0941 0942 0955 0956'.split();D={}
a=np.load(T/'cuffCache.npz');cuff541.apply(s,o)
for i in [171,37,130]:
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 for k in ('0941','0942'):
  v,t=b16.geom(o[k],dg)
  print(i,k,len(v),len(t),len(o[k].data.shape_keys.key_blocks[0].data),len(o[k].data.uv_layers),np.max(np.abs(v[:297]-a[k][i])),np.max(np.abs(v[-21:]-a['0938'if k=='0941'else '0939'][i,np.load(ROOT541/'Tools/cuff541.npz')[k+'J']])),flush=True)
  print('UV',[(n.name,n.domain,n.data_type)for n in o[k].data.attributes if n.domain=='CORNER'],flush=True)
  D[k+str(i)]=v;D[k+'f']=t
np.savez(T/'cuffInit.npz',**D)
