"""Surface binding for V47 garment solve. No V46 support or legacy UV vertex lookup."""
from skin import *
import sys
sys.path.insert(0,str(root/'Anatomy'))
import drive as d
v=d.body['pos'].astype(float);reg=d.body['region']
def reduce(p,g,s):
 return np.unique(np.c_[np.rint(p/s),g],axis=0,return_index=True)[1]
tag=np.choose(reg,[0,1,1,4,2,3,2,3,0,0,5,6,0,0,0,0])
indices=reduce(v,tag,.015);indices=indices[(tag[indices]>0)&(v[indices,2]>.758)]
legs=reduce(v,reg,.010);legs=legs[(reg[legs]>=3)&np.isin(reg[legs],[3,10,11,12,13])&(v[legs,2]>.58)]
shorts=reduce(d.pant['pos'],d.pant['region'],.009)
hand={}
for id,j in [(848,8),(844,9)]:
 ids0=np.flatnonzero(reg==j)
 hand[id]=ids0[reduce(v[ids0],reg[ids0],.007)]
def surfaces(a,r,b):
 global live
 live=[]
 full=[]
 for i in range(0,len(a),28):
  sl=slice(i,i+28)
  delta,sd=d.features(a[sl])
  p=d.lbs(d.body,r[sl],b[sl]*1000);p[:,d.ix]+=np.rint(delta*100)/100
  sh=d.lbs(d.pant,r[sl],b[sl]*1000)+np.rint(sd*100)/100
  live.append((p*.001).astype('f'))
  full.append([p[:,indices],p[:,legs],sh[:,shorts],p[:,hand[844]],p[:,hand[848]]])
 live=np.concatenate(live)
 shell,leg,sh,right,left=[np.concatenate(x)*.001 for x in zip(*full)]
 return (shell-b[:,1:2])@r[:,1]+bind[1],tag[indices],{849:leg,850:sh,848:left,844:right}
def report():
 return {'body':len(v),'shorts':len(d.pant['pos']),'body_proxy':np.bincount(tag[indices]).tolist(),'thigh_proxy':len(legs),'shorts_proxy':len(shorts),'hand_proxy':{k:len(u)for k,u in hand.items()}}

