"""E: bounded local affine gradients under deep hip flexion. No clip names or event neighbours."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'Engine'))
from build import *
from tissue import kernels
def stabilize(rest,source,radius):
 # Fit an affine deformation in ball neighbourhoods. A small identity prior handles thin shells.
 _,idx=np.unique(np.rint(rest/(radius*.64)),axis=0,return_index=True)
 anchors=rest[idx]
 K,U=kernels(rest,radius)
 centers=K@rest;mu=apply(K,source)
 Ap=(K@(rest[:,:,None]*rest[:,None,:]).reshape(-1,9)).reshape(-1,3,3)-centers[:,:,None]*centers[:,None,:]
 eps=np.eye(3)*(.15*radius)**2
 inv=np.linalg.inv(Ap+eps)
 B=np.stack([apply(K,source*rest[None,:,i,None])-mu*centers[None,:,i,None] for i in range(3)],-1)
 mat=(B+eps)@inv
 left,s,right=np.linalg.svd(mat)
 # Ensure a proper rotation before bounding the principal stretches.
 left[...,:,2]*=np.where(np.linalg.det(left@right)<0,-1.,1.)[...,None]
 F=(left*np.clip(s,.66,1.41)[...,None,:])@right
 ret=apply(U,mu-np.einsum('tfij,fj->tfi',F,centers))
 for i in range(3):ret+=apply(U,F[:,:,:,i])*rest[None,:,i,None]
 return ret
def candidate(anim,raw,pose,contact,features):
 r,b=matrices(anim);j=b[:,1:2];R=r[:,1]
 alpha=ease(np.minimum(features['hipL'],features['hipR']),.52,1.20)
 # Only the part of the response affected by bilateral deep flexion is redistributed.
 if not np.any(alpha):return contact
 L={k:(raw[k]-j)@R+bind[1]for k in pose}
 D={k:(pose[k]+contact[k])@R for k in pose}
 def group(parts,radius,weight):
  rest=np.concatenate([xyz[sel(k)]for k in parts])
  base=np.concatenate([L[k]+D[k]for k in parts],axis=1)
  shaped=stabilize(rest,base,radius)
  scale=weight(rest)
  delta=(shaped-base)*(alpha[:,None,None]*scale[None,:,None])
  fields=np.split(delta,np.cumsum([L[k].shape[1]for k in parts[:-1]]),axis=1)
  for k,d in zip(parts,fields):D[k]=D[k]+d
 group([940,944,946],.033,lambda p:.92*ease(p[:,2],1.095,.943))
 for ss,c in [(938,941),(939,942)]:group([ss,c],.021,lambda p:.79*ease(p[:,2],1.212,1.112))
 # Move connected accessories with the correction of their support.
 for k,parts in [(951,[940,944,946]),(955,[938,941]),(956,[939,942])]:
  x=xyz[sel(k)];p0=np.concatenate([xyz[sel(o)]for o in parts])
  v=np.concatenate([D[o]-(pose[o]+contact[o])@R for o in parts],axis=1)
  field=apply(weight(x,p0,.018,11),v)
  if k==951:D[k]=D[k]+field
  else:D[k]=D[k]+field.mean(1,keepdims=True)
 return {k:D[k]@R.transpose(0,2,1)-pose[k]for k in D}
def run():
 clips=json.loads((p/'Motion/clips.json').read_bytes())
 for c in clips:
  key=c['id'];a=np.fromfile(p/'Motion'/(key+'.bin'),'<f4').reshape(-1,156,7);n=len(a)
  raw,x,d,caps,m,cost=calc(a,c['fps'])
  import build
  for branch in ('D','E'):
   dest=p/branch;dest.mkdir(exist_ok=True)
   build.out=dest
   q=d if branch=='D' else candidate(a,raw,x,d,m)
   packet('pose',raw,x,n,key)
   packet('collision',{k:raw[k]+x[k]for k in x},q,n,key)
   (dest/(key+'-caps.gz')).write_bytes(compress(caps.tobytes()))
   print(branch,key,n,flush=True)
if __name__=='__main__':run()
