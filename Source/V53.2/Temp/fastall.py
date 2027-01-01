import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from skirt532 import *
from hits532 import sample,faces,parts
d=dict(np.load(U/'R1.npz'));V=np.load(U/'filmR1.npy',mmap_mode='r');fs=np.load(U/'trisR1.npy',mmap_mode='r');lab=d['ids'][d['part']];p=np.load(U/'filmR0.npy',mmap_mode='r')[1]
for k in list(parts):
 if k not in ('skin','inner','self','coat','waist','coatSide','sideWhite','sideSelf','coatSelf','midWhite','turnWhite','sideMid','sideTurn','midTurn','belt','coatMiddle','coatTurn','skinSide','skinMid','skinTurn','innerSide','innerMid','innerTurn'):del parts[k]
shift=np.zeros_like(p)
for n in ('Dress','0940','Cascade','Middle','Turn','0953'):
 m=lab==n;shift[m]=tuck(p[m].astype(float),n)-(V[1,m]-p[m])
for t in [1,13,37,85]+list(range(120,171)):
 g=faces(d,fs[t])
 base=np.abs(V[1,:,0]-p[:,0])
 fac=(np.abs(V[t,:,0]-np.load(U/'filmR0.npy',mmap_mode='r')[t,:,0])/np.maximum(base,.001)).clip(0,1)
 q=V[t]+shift*fac[:,None]
 o=sample(q,g)
 if any(o.values()):print(t,{k:n for k,n in o.items() if n},flush=True)
