from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.12'/'Tools'))
from b12 import *
H=Path(__file__).resolve().parents[1]
U=H/'Temp';A=H/'Audit';O=H/'Review'
T=H.parent/'V53.12/Temp'
V=np.load(T/'Z1.npy',mmap_mode='r')
D=V[:,np.flatnonzero(k.lab=='Dress')].astype('d')
P=V[:,len(k.v):len(k.v)+len(k.q)]
I=np.flatnonzero(k.lab=='Dress')
F=np.searchsorted(I,k.F[(k.lab[k.F]=='Dress').all(1)])
E=k.edges(F);x,y,z=D[0].T
_,i=np.unique(np.round(D[0]*1.e3),axis=0,return_inverse=True);i=i.reshape(-1)
u,a,c=np.unique(np.sort(i[np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])],1),axis=0,return_index=True,return_counts=True)
border=np.isin(i,u[c==1])
if __name__=="__main__":
 print(D.shape,P.shape,F.shape,E.shape,flush=True)
 s,o,src=get12('Z1');activate(s,0);dg=C.evaluated_depsgraph_get()
 Dr=o['Dress'];p,t=geom(Dr,dg)
 print('mods',[(m.name,m.type)for m in Dr.modifiers]);print('mesh',len(p),len(t),len(Dr.data.vertices),np.max(abs(D[0]-p)),np.array(Dr.matrix_world))
 for cut in [1120,1200,1250,1300,1350,1400]:
  m=(z>=cut)&(z<cut+50)
  print(cut,m.sum(),np.sum(m&border),D[0][m].min(0).round() if m.any() else '-')
 for n in (0,37,130,160,171):
  t=tree(P[n],k.T);L=np.array([t.find_nearest(p)[3]for p in D[n]])
  for name,m in [('all',z>1130),('sides',(abs(x)>78)&(abs(y)<85)&(z>1160)),('border',(z>1150)&border),('armhole',(z>1150)&border&(abs(x)>42)&(z<1370))]:
   print(n,name,m.sum(),np.percentile(L[m],[0,50,95,99,100]).round(2),D[0][m][L[m].argmax()].round(2),flush=True)
  if n==0:
   for j in np.flatnonzero((z>1150)&border&(x>0)):print('edge',j,D[0,j].round(1),round(L[j],2))
