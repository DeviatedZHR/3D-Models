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
s0,obs=load541('B1',out);C.view_layer.update()
import hashlib
sha=hashlib.sha256(out.read_bytes()).hexdigest();print(sha,flush=True)
assert len(obs['0941'].data.vertices)==396
geom={k:np.zeros((172,396,3))for k,_,_,_ in pairs};extra=[];area=[];gap=[];ref={}
sets=[]
data=np.load(R/'Tools/cuff541.npz');rows={}
for i in dict.fromkeys([171,37,130,0,1,16,76,110,150,160,*range(172)]):
 s0.frame_set(i);dg=C.evaluated_depsgraph_get();rows[i]={}
 for k,s,w,b in pairs:
  a,fa=b16.geom(obs[k],dg);z,fz=b16.geom(obs[s],dg)
  white,fw=b16.geom(obs[w],dg)
  star,fs=b16.geom(obs[b],dg)
  geom[k][i]=a
  lo,hi=(0,453)if b=='0955'else(238,695)
  fs=fs[(fs.min(1)>=lo)&(fs.max(1)<hi)]
  other=np.r_[0:lo,hi:len(star)]
  if len(other):extra.append(float(np.linalg.norm(star[other]-X[b][i,other],axis=1).max()))
  new=fa[468:]
  area.append(float(np.linalg.norm(np.cross(a[new[:,1]]-a[new[:,0]],a[new[:,2]]-a[new[:,0]]),axis=1).min())*.5)
  if i==171:
   ref[k]=fa
   edges=np.sort(fa[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1)
   e,ct=np.unique(edges,axis=0,return_counts=True)
   orig=np.sort(np.c_[data[k+'I'],np.roll(data[k+'I'],-1)],axis=1)
   close=np.sort(np.c_[np.arange(375,396),np.roll(np.arange(375,396),-1)],axis=1)
   sets.append({'object':k,'nodes':len(a),'extra_triangles':len(new),'inner_shared_edges':sum(bool(np.any(np.all(e==q,1)))for q in orig),'sleeve_match_edges':sum(bool(np.any(np.all(e==q,1)))for q in close),'raw_incidence_three':int((ct>=3).sum())})
  tr=b16.tree(a,fa);ts=b16.tree(z,fz)
  q=np.asarray(b16.selfcheck(tr,fa),int).reshape(-1,2)
  if len(q):q=q[np.linalg.norm(a[fa[q[:,0]]][:,:,None]-a[fa[q[:,1]]][:,None,:],axis=3).min((1,2))>.001]
  h=count(a,fa,z,fz,True)
  checks=[len(q),len(h),count(a,fa,white,fw),count(z,fz,white,fw),count(a,fa,star,fs),len(b16.selfcheck(ts,fz))]
  err=float(np.linalg.norm(a[-21:]-z[data[k+'J']],axis=1).max())
  rows[i][k]=[checks,err]
  if (sum(checks) and i in [171,37,130,0,1,16,76,110,150,160])or i in [171,37,130]:print(k,i,checks,'err',round(err,5),'self',np.unique(fa[q])[:22],'sx',np.unique(fa[h[:,0]])[:22],flush=True)
print({k:np.sum([r[k][0]for r in rows.values()],0).tolist()for k,_,_,_ in pairs})
result={'hash':sha,'scope':'Formal readback, 172 whole frames; excludes coincident vertices (<.001 mm) on sewn edges. Counts: cuff self, cuff to sleeve, cuff to white inner, sleeve to white inner, cuff to stars, sleeve self. Second item per frame = maximum seam gap mm.','topology':sets,'non_star_0956_delta_mm':max(extra),'minimum_area_mm2':min(area),'frame_max_seam_mm':max(r[k][1] for r in rows.values()for k in r),'total':{k:np.sum([r[k][0]for r in rows.values()],0).tolist()for k,_,_,_ in pairs}}
print(result,flush=True);result['frames']=rows
np.savez(T/'cuffFinal.npz',**geom,**{k+'F':f for k,f in ref.items()})
(R/'Audit/cuffFormal.json').write_text(json.dumps(result,indent=1),'utf8')


