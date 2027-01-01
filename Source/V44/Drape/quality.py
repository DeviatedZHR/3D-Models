from base import *
import sys
for n in [940,944,946,938,941,939,942]:
 T=I[n]
 sel=T[(P[n][T].mean(1)[:,1]<-.085)&(P[n][T].mean(1)[:,2]<1.)] if n==946 else T
 samples=[F[t] for t in [790,791,893,894,1057,1058,1065,1067,1192,1344,1360]]
 if n==946:samples=[F[t]for t in range(1057,1066)]
 print(n)
 def lens(x):
  h=x[:,sel]
  return length(h[:,:,1]-h[:,:,2])
 A0=A[n][samples]
 L0=lens(A0).clip(.002)
 for name in ['ref']+sys.argv[1:]:
  Y=A0.copy()
  if name!='ref': Y+=np.load(S/(name+'.npz'))['Game_%04d'%n][samples]
  lengths=lens(Y);ll=lengths/L0
  print(name,np.round(np.percentile(ll,[90,99,99.9,100]),3),mm(np.max(lengths)))
