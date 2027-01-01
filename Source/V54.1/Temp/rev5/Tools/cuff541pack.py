from cuff541build import *
out={}
for k,s,w,b in pairs:
 I,J,P,M,o,l,h,m,F=topology((k,s,w,b))
 raw=Z[k+'R'];q=Z[k+'171'];r=P[s][171,J]@M.T+o
 u,_,v=np.linalg.svd((q-q.mean(0)).T@(raw-raw.mean(0)))
 rest=(r-q.mean(0))@(u@v)+raw.mean(0);a=raw[I];z=rest[l]*(1-m[:,None])+rest[h]*m[:,None]
 out[k+'rest']=np.vstack([*[a*(1-t)+t*z for t in (.28,.68,.91)],rest])*.001
 out.update({k+key:value for key,value in [('I',I),('J',J),('l',l),('h',h),('m',m),('F',F)]})
np.savez(R/'Tools/cuff541.npz',**out)
