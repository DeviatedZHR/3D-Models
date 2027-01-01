from cuff541rigid import *
data=dict(np.load(R/'Tools/cuff541.npz'))
for kw in pairs:
 k,s,w,b=kw;cr,sr,f,z,ca,ind,Q,A,I,J=build(kw)
 data[k+'warp']=np.r_[ca,np.zeros((99,3))]
 data[k+'mix']=np.r_[np.ones(297),np.zeros(99)]
 data[s+'warp']=f
 data[s+'mix']=soft((z+104)/50)
 data[b+'warp']=(X[b][37]-A[37])@Q[37].T
 data[b+'mix']=np.zeros(len(X[b][0]))
 lo,hi=(0,453)if b=='0955'else(238,695);data[b+'mix'][lo:hi]=1
np.savez(R/'Tools/cuff541.npz',**data)
