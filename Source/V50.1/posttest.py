from test_bind import *
sys.path.insert(0,'Browser')
from region import count
patch,P,J,W=create()
r,b=at('guide',7);old0=np.load(D/'Pilot/guide-007.npz')
idx=np.flatnonzero(np.isin(owner,pieces));p=xyz[idx];x,y,z=abs(p[:,0]),p[:,1],p[:,2]
def probe(bump,force,cx=.111,cy=.026,cz=1.206):
 a=P[idx].copy()
 fall=np.exp(-((x-cx)/.036)**2-((z-cz)/.030)**2-((y-cy)/.027)**2)
 a[:,1]+=bump*fall
 aa=old0['raw'].copy()
 q=lbs(a,J[idx],W[idx],r,b)
 t=(a-bind[3])@r[3].T+b[3]
 aa[idx]=q+(t-q)*(fall*force)[:,None]
 return count('guide-007',aa,old0['raw972'])
for strength in [-.01,0.,.006,.012,.018,.023]:
 print(strength,[probe(strength,h)for h in [0,.2,.45,.7]])
