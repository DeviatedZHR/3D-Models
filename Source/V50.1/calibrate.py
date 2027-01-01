"""Surface-distance protection and source channel migration. No chronological input."""
from base import *
from scipy.sparse.csgraph import dijkstra
from engine import seam50,guard50,strain50
from functools import lru_cache
def apply():
 out={};ft=np.ones(len(xyz));contacts=np.ones(len(xyz))
 anch=extra[974]['anchors']
 for k,width in [(937,24),(938,112),(939,112),(940,32)]:
  a=sel(k);p=xyz[a];u,inv=np.unique(p,axis=0,return_inverse=True);inv=inv.reshape(-1)
  e=edges(inv[tris(k)]);l=length(u[e[:,0]]-u[e[:,1]])
  c=csr_matrix((l,e.T),shape=(len(u),len(u)))
  pin=np.r_[pairs[:,0],anch];pin=inv[pin[owner[pin]==k]-a.start]
  ds=dijkstra(c,directed=False,indices=np.unique(pin),min_only=True)[inv]*1000
  assert np.isfinite(ds).all()
  out[str(k)+'_mm']=ds.astype('f')
  out[str(k)]=smooth(ds/width).astype('f')
  seam50.gain[k]=out[str(k)][None,:,None]
  ft[a]=smooth(ds/({937:40,938:158,939:158,940:95}[k]))
 ft[sel(943)]=0
 # Retire actuator displacements on modified vertices only. History stays on the original bank.
 with np.load(D/'patch.npz') as mp:
  for k in pieces:contacts[sel(k)][mp['id'+str(k)]]=0
 ft[sel(946)]=contacts[sel(946)]
 ft[pairs[:,0]]=ft[pairs[:,1]]
 out['source_fit']=ft;out['source_authored_contact']=contacts
 strain50.ranges=out;strain50.pattern.cache_clear()
 # The material-space support envelope reaches full strength only beyond the
 # two folded lips. Store both physical distance and actuator calibration.
 guard50.ranges=dict(out)
 for k in ('938','939'):
  ds=out[k+'_mm']
  val=ds*smooth((ds-8.)/51.)
  guard50.ranges[k+'_mm']=val;out[k+'_support_mm']=val
 return ft,contacts,out
@lru_cache(8)
def support(k):
 # As in V50, reduce a full source take to a scalar using invariant pelvis pose
 # and the already verified shorts-only cache. Never read clothing solve output.
 from engine import surface47 as surf,pose
 from readout import bodycache
 a=stream(k);r,b=s.matrices(a);j=(b-b[:,1:2])@r[:,1]+bind[1]
 level=[]
 for h in (101,109):
  u=j[:,h+2]-j[:,h]
  level.append((np.arctan2(-u[:,1],-u[:,2]),pose.angle(u,j[:,h+4]-j[:,h+2])))
 sit=pose.ease(np.minimum(level[0][0],level[1][0]),.8,1.47)*pose.ease(np.minimum(level[0][1],level[1][1]),.80,1.39)
 if sit.max()<=.10:return None
 q=surf.shorts;d=bodycache(k)
 Q=extra[973];m=np.zeros((len(a),len(Q['pos']),3))
 m[:,d['shorts_idx']]=d['shorts']
 h=np.stack([lbs(Q['pos'][q],Q['ids'][q],Q['weights'][q],rr,bb)[:,2] for rr,bb in zip(r,b)])+m[:,q,2]
 return float(np.percentile(h.min(1)[sit>sit.max()*.90]-.011,7))

