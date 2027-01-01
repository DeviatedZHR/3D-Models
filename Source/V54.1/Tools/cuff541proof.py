from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R.parent/'V53.16/Tools'))
import b16
X=dict(np.load(T/'cuffCache.npz'))
def count(va,fa,vb,fb,raw=False):
 z=np.asarray(b16.hits(b16.tree(va,fa),b16.tree(vb,fb)),dtype='i').reshape(-1,2)
 if len(z):
  z=z[np.linalg.norm(va[fa[z[:,0]]][:,:,None]-vb[fb[z[:,1]]][:,None,:],axis=3).min((1,2))>.001]
 if raw:return z
 return len(z)
pairs=[('0941','0938','0935','0955'),('0942','0939','0936','0956')]
sys.path.insert(0,str(R/'Tools'));from base541 import load541,C,out
import cuff541,json
s0,obs=load541('B1',out);cuff541.apply(s0,obs);C.view_layer.update()
data=np.load(R/'Tools/cuff541.npz');rows={}
for i in dict.fromkeys([171,37,130,0,1,16,76,110,150,160,*range(172)]):
 s0.frame_set(i);dg=C.evaluated_depsgraph_get();rows[i]={}
 for k,s,w,b in pairs:
  a,fa=b16.geom(obs[k],dg);z,fz=b16.geom(obs[s],dg)
  white,fw=b16.geom(obs[w],dg)
  star,fs=b16.geom(obs[b],dg)
  lo,hi=(0,453)if b=='0955'else(238,695)
  fs=fs[(fs.min(1)>=lo)&(fs.max(1)<hi)]
  tr=b16.tree(a,fa);ts=b16.tree(z,fz)
  q=np.asarray(b16.selfcheck(tr,fa),int).reshape(-1,2)
  if len(q):q=q[np.linalg.norm(a[fa[q[:,0]]][:,:,None]-a[fa[q[:,1]]][:,None,:],axis=3).min((1,2))>.001]
  h=count(a,fa,z,fz,True)
  checks=[len(q),len(h),count(a,fa,white,fw),count(z,fz,white,fw),count(a,fa,star,fs),len(b16.selfcheck(ts,fz))]
  err=float(np.linalg.norm(a[-21:]-z[data[k+'J']],axis=1).max())
  rows[i][k]=[checks,err]
  if (sum(checks) and i in [171,37,130,0,1,16,76,110,150,160])or i in [171,37,130]:print(k,i,checks,'err',round(err,5),'self',np.unique(fa[q])[:22],'sx',np.unique(fa[h[:,0]])[:22],flush=True)
print({k:np.sum([r[k][0]for r in rows.values()],0).tolist()for k,_,_,_ in pairs})
(R/'Audit/cuffProof.json').write_text(json.dumps(rows))
