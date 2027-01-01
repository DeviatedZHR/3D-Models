import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from skirt532 import *
from hits532 import sample,faces,parts
d=dict(np.load(U/'R0.npz'));V=np.load(U/'filmR0.npy',mmap_mode='r');fs=np.load(U/'trisR0.npy',mmap_mode='r');lab=d['ids'][d['part']];p=V[1].copy()
for k in list(parts):
 if k not in ('skin','inner','self','coat','waist','coatSide','sideWhite','sideSelf','coatSelf','midWhite','turnWhite','sideMid','sideTurn','midTurn','belt','coatMiddle','coatTurn','skinSide','skinMid','skinTurn','innerSide','innerMid','innerTurn'):del parts[k]
shift=np.zeros_like(p)
for n in ('Dress','0940','Cascade','Middle','Turn','0953'):
 shift[lab==n]=tuck(p[lab==n].astype(float),n)
for t in [1,130]:
 g=faces(d,fs[t])
 for a in [1,.85,.65,.45,.25,.1,0]:
  q=V[t]+shift*a
  o=sample(q,g);print(t,a,{k:n for k,n in o.items() if n})
  if a==1. and t==1:np.save(U/'fast.npy',q)
