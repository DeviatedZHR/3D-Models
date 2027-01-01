"""Small exact-frame surface experiments for development only. No action tags in solver."""
import sys,time,numpy as np
from joint48 import *
import stages48,refit
def test(tag):
 a=read(tag);R,B=matrices(a);rot=R[:,1];b=B[:,1:2]
 def loc(v):return (v-b)@rot+bind[1]
 def world(v):return (v-bind[1])@rot.transpose(0,2,1)+b
 j=loc(B);f=dict(np.load(root/'Scratch'/('probe_'+tag+'.npz')))
 src={k:f[('pre'if k<940 else 'final')+str(k)]for k in [938,939,940,944,946]}
 m=dict(np.load(root/'Engine'/(tag+'.npz')))
 T={k:loc(v)for k,v in src.items()}
 goals={k:loc(src[k]+v)for k,v in refit.armfit(a,src).items()}
 import surface47
 body,reg,_=surface47.surfaces(a,R,B)
 dual(j,T,m,goals,None,body[:,np.isin(reg,[1,4])])
 out={k:world(v)for k,v in T.items()}
 stages48.capture(tag,{'joint':out},root/'Anatomy')
if __name__=='__main__':test(sys.argv[1])
