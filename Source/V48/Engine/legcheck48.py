from stocking48 import *
import sys
sys.path.insert(0,str(root/'Quality'))
import base as u
z=u.model.load()
for tag,n in [('legacy',473),('legacy',492),('seat',63),('rise',139),('overhead',28)]:
 a,parts,tracks,src,info=u.load48(z,u.tracks48()[tag],u.OUT)
 m=u.matrices(a);q,files,ranges=u.surfaces(root/'Anatomy');D=u.deltas(root/'Anatomy',tag,ranges,len(a))
 v=u.skin(u.fit(z['p'],parts,n),z['ids'],z['w'],m[n]);u.model.apply(v,tracks.get(n,[]))
 b=u.shape(u.skin(q[0],q[1],q[2],m[n]),D,n)
 R,B=matrices(a);print(tag,n+1)
 for k,h in [(959,101),(960,109)]:
  A,off,dr=correspond(k);pad=v[sel(k)]-A@b[:len(d.p)]
  pr=dot(pad,dr@R[n,h+2].T);p=xyz[sel(k)]
  print(k,[(i,int((pr[g]<0).sum()), np.round(np.min(pr[g]),2))for i in range(0,500,50)if (g:=(p[:,2]*1000>=i)&(p[:,2]*1000<i+50)).any()])

