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
a=dict(np.load(T/'yoke541arc.npz'));v=a['base'];ii=a['si'];ww=a['sw'];gap=a['gap']
def ramp(x):x=np.clip(x,0,1);return x*x*(3-2*x)
pts=abs(v[:,0]);y=v[:,1];z=v[:,2]
dist=cKDTree(v[a['rims']]).query(v)[0]
alpha=ramp((pts-77)/11)*ramp((1285-z)/15)*ramp((z-1217)/18)*ramp((y+88)/14)*ramp((40-y)/15)*ramp((dist-4)/12)
new=(np.maximum(.594-gap,0)*alpha)
v+=(bn[ii]*ww[:,:,None]).sum(1)*new[:,None]
gap+=new
print('soften',np.count_nonzero(new),new.max())
a['base']=v;a['gap']=gap
np.savez(T/'yoke541q.npz',**a)
