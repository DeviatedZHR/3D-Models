from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';D=np.load(T/'tieGeom.npz')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def components(n):
 p,f=D[n+'p'],D[n+'f']
 I=f.ravel();J=np.roll(f,1,axis=1).ravel();G=coo_matrix((np.ones(len(I)),(I,J)),shape=(len(p),len(p)))
 N,labs=connected_components(G,directed=False)
 return [np.where(labs==i)[0] for i in range(N)]
if __name__=='__main__':
 for n in ['Metal','Seat','Pin','0948','0949','0950']:
  p=D[n+'p']
  for i,ii in enumerate(components(n)):
   v=p[ii];print(n,i,ii.min(),ii.max(),len(ii),v.mean(0).round(1),v.min(0).round(1),v.max(0).round(1))
c=np.array([0.,-141.,1316.])
w=np.array([[1.,0.,0.],[0.,.7,.71414284],[0.,-.71414284,.7]]).T
def fl(p):return (p-c)@w
def inv(q):return q@w.T+c
