from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R.parent/'V53.16';sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
sys.path.insert(0,str(R.parent/'V53.14/Tools'))
from tailor14 import b,bt,bn,L,loops,field
d=np.load(A/'Tools/inner16.npz');s=np.load(A/'Temp/D1_dress.npz')
p=d['base'];f=s['f'];Q=s['p'];si=d['si'];sw=d['sw']
ang=np.deg2rad(148)
def xy(q):
 x,y,z=(q-np.array([69,26,1319])).T
 return np.array([821+(x*np.cos(ang)+y*np.sin(ang))*531/237,242-z*531/237]).T
q=next(t for t in loops(f)if len(t)>200 and np.mean(p[t,0])>0)
jj=np.argmin(p[q,2]);q=np.roll(q,126-jj)

from scipy.spatial import cKDTree
from cutmesh16 import k
src=np.load(T/'yoke541_dress.npz')
p=src['p'].astype('d');f=src['f']
ny=dict(np.load(R/'Tools/yoke541.npz'));ns=ny['si'];nw=ny['sw'];g=ny['gap'];v=ny['base']
body=np.load(A/'Temp/D1.npy',mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]
def smooth(q):q=np.clip(q,0,1);return q*q*(3-2*q)
w=v.copy();w[:,0]=abs(w[:,0]);x,y,z=w.T
width=cKDTree(w[ny['rims']]).query(w)[0]
mix=1-smooth((width-10)/8)
reg=smooth((z-1255)/16)*(1-smooth((z-1336)/17))*smooth((abs(y)-23)/11)
gap=g*(1-reg*mix)+(float(sys.argv[1])+.145*smooth(width/11.)**2)*reg*mix
dist=L(w-np.array([80.57,42.71,1277.48]))
adj=1-smooth((dist-9)/5)
gap=(gap*(1-adj)+np.minimum(gap,.00134)*adj)
jj=np.where(abs(g-gap)>1e-7)[0]
base=(body[:,ns[jj]]*nw[None,jj,:,None]).sum(2)
p[:,jj]=base+(p[:,jj]-base)*(gap[jj]/g[jj])[None,:,None]
v[jj]+=(bn[ns[jj]]*nw[jj,:,None]).sum(1)*(gap[jj]-g[jj])[:,None]
ny['gap']=gap;ny['base']=v
np.savez(T/'yoke541taper_dress.npz',p=p.astype('f'),f=f)
np.savez(T/'yoke541taper.npz',**ny)
print(gap[jj].min(),len(jj),gap[ny['rims']].max(),flush=True)
