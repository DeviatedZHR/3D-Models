from base import *
from diag import render,write
s4=dict(np.load(S/'s5.npz'))
v=[x for x in json.loads(Path('../Work/views44.json').read_bytes()) if x['id']=='zoom1065'][0]
f=F[1065];ca=np.cos(.5);sa=np.sin(.5);cb=np.cos(.16);sb=np.sin(.16)
sz=600/.67
gallery=[]
for n in [940,944,946,951,953,849]:
 dx=s4.get('Game_%04d'%n)
 X=A[n][f]+(dx[f] if dx is not None else 0)
 a,b,c=(X-[v['cx']-.017,v['cy'],.65]).T
 r=a*ca+b*sa;h=a*sa-b*ca
 y=c*cb-h*sb;z=h*cb+c*sb
 xx=r/(1-z*.18)*sz+410; yy=-y/(1-z*.18)*sz+300
 mask=(xx>530)&(xx<649)&(yy>422)&(yy<468)
 print(n,sum(mask))
 if sum(mask):print(mm(P[n][mask].mean(0)),mm(loc(1065,n,X)[mask].mean(0)),0 if dx is None else mm(dx[f][mask].mean(0)))
 rgb=np.full((180,250,3),37,'uint8')
 dep=np.ones((180,250))*-1e5
 render(np.stack((xx-440,yy-322,z*sz),1),I[n],dep,rgb,np.array([[200,195,195]],'f'),0)
 gallery.append(rgb)
write(S/'projection.png',[gallery[:3],gallery[3:]])
