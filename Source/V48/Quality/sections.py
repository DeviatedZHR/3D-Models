"""Supplementary partition of the unchanged V47 all-pairs evaluator."""
from base import *
from geometry import refit,solid,crossing,ray_hits,along,dot
from math import ceil,sqrt
extra=('sleeve_near','sleeve_mid','sleeve_free','skin_near','skin_mid','skin_free','skin_sleeve','body_socks','body_boot','coat_side','coat_white','side_white')
def sections(z,pack):
 t=pack[0];n=len(z['p'])
 labels=np.r_[z['obj'],np.zeros(max(1,np.max(t)+1-n),'i')][t[:,0]].astype('i')
 classes=np.full(len(t),-1,'i')
 for k,j in [(938,37),(939,64)]:
  mask=labels==k;p=z['p'][t[mask]].mean(1)
  a,b=z['pivot'][[j,j+4]];d=(p-a)@((b-a)/np.linalg.norm(b-a))
  classes[mask]=np.where(d<67,0,np.where(d<=250,1,2))
 return classes,labels
@njit(cache=True,nogil=True)
def eval_sections(V,T,N,pairs,allow,eyes,axes,indices,oldn,classes,labels):
    ngroups=oldn+len(extra)
    B=refit(V,T,N)
    counts=np.zeros((ngroups,5))
    lengths=np.zeros((ngroups,len(eyes),4))
    stack=np.empty((128,2),np.int32)
    for pair in range(len(pairs)):
        root,other,g,use_hand,check_solid,lo,high=pairs[pair]
        stack[0,0]=root
        stack[0,1]=other
        top=1
        total=0
        while top:
            top-=1
            x,y=stack[top,0],stack[top,1]
            if B[x,0]>B[y,3] or B[x,3]<B[y,0] or B[x,1]>B[y,4] or B[x,4]<B[y,1] or B[x,2]>B[y,5] or B[x,5]<B[y,2]:continue
            if N[x,2]==0 or N[y,2]==0:
                if N[x,2]==0 and (N[y,2]>0 or N[x,0]-x>=N[y,0]-y):
                    stack[top,0],stack[top,1]=x+1,y
                    stack[top+1,0],stack[top+1,1]=N[x,1],y
                else:
                    stack[top,0],stack[top,1]=x,y+1
                    stack[top+1,0],stack[top+1,1]=x,N[y,1]
                top+=2
                continue
            for first in range(N[x,1],N[x,1]+N[x,2]):
                if use_hand and not allow[first]:continue
                for second in range(N[y,1],N[y,1]+N[y,2]):
                    p,line,l,dep=crossing(V,T,first,second)
                    if l==0:continue
                    # Keep all primary measurements. Extra bins are an independent, disjoint split.
                    group=-1; other_group=-1
                    if g==5:
                        group=oldn+classes[first]
                    elif g==13:
                        if classes[second]>=0:
                            group=oldn+3+classes[second]
                            other_group=oldn+6
                    elif g==14:
                        group=oldn+7 if labels[second] in (959,960) else oldn+8
                    elif g==8:
                        if labels[first]==940:
                            group=oldn+9 if labels[second]==944 else oldn+10
                        else:group=oldn+11
                    for k in (group,other_group):
                        if k<0:continue
                        counts[k,0]+=1
                        counts[k,1]+=l
                        counts[k,2]=max(counts[k,2],dep)
                    total+=1
                    counts[g,1]+=l
                    counts[g,2]=max(counts[g,2],dep)
                    steps=ceil(l/5.)
                    for s in range(steps):
                        q=along(p,line,(s+.5)*l/steps)
                        for j in range(len(eyes)):
                            if ray_hits(V,T,N,B,-1,q,eyes[j],True):continue
                            proj=dot(line,eyes[j])
                            a=l/steps*sqrt(max(0.,1.-proj*proj))
                            for k in (np.int64(g),group,other_group):
                                if k<0:continue
                                lengths[k,j,0]+=a
                                for c in range(3):lengths[k,j,c+1]+=a*q[c]
            # End of a leaf pair.
        counts[g,0]+=total
        if total and check_solid:
            counts[g,3]=max(counts[g,3],solid(V,T,N,B,root,indices[lo:high],axes))
        if total:counts[g,4]+=1
    return counts,lengths

