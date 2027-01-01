from basis import *
from fix import gate
f=l['faces'];P=l['pos'].astype('d')
effective=gate((P[:,2]-.962)/.064)
E=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
e,n=np.unique(E,axis=0,return_counts=True)
effective[np.unique(e[n==1])]=0.
effective[l['anchors']>=0]=0.
th=np.where(np.isin(b['region'],[10,11])&(b['pos'][:,2]>.545))[0]
X,Y,Z=p.T
a=gate((-Y-48)/76)*gate((193-np.abs(X))/63)*gate((967-Z)/84)*gate((np.abs(X)-4.)/40.)
si=np.where(a>0)[0]
np.savez_compressed(Path(__file__).with_name('support.npz'),dress=p*.001,P=P,F=f,effective=effective,skirt=si,apron=a[si],bind=sk.bind,thigh=th,J=b['ids'][th],T=b['pos'][th],W=b['weights'][th],side=np.where(b['region'][th]==10,1,-1))

