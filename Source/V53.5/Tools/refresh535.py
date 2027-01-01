from kit535 import *
w=np.load(U/'film.npy',mmap_mode='r')
for f in [0,171,37,130,140,160]:
 pc=len(v);sc=pc+len(q);np.savez(U/('proto%d.npz'%f),p=w[f,pc:sc],u=w[f,sc:],v=w[f,:pc])
from thigh535 import sections
J={}
for who,m in [('X1',q),('T1',body())]:
 rad,area,extreme=sections(m,T)
 J[who]={'radii':rad.round(3).tolist(),'areas':area.round(2).tolist()}
(A/'cross.json').write_text(json.dumps(J,separators=(',',':')))
