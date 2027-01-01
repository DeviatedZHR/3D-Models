"""Close-up cameras for the F171 study; F037 uses actual evaluated triangles."""
import numpy as np,sys
import raster532 as r
from raster532 import U,save,render
for k in (sys.argv[1:] or ['R0','R1','D','X']):
 d=r.load(k);lab=d['labels'];ff=d['f'];ref=k in 'DX'
 p=d['v'][1] if ref else np.load(U/('natural'+k+'.npz'))['v'][0]
 if not ref:ff=ff[lab[ff[:,0]]!='0012']
 if k in ('R0','R1'):
  sew=np.load(U/('sewn'+k+'.npz'))
  sewn=sew['f']+len(p)
  ff=np.vstack([ff,sewn]);p=np.vstack([p,sew['v'][171]])
 for idx,a,ctr,scale in [(0,0,(0,0,1220),540),(1,0,(0,-67,1319),313),(2,-17,(-205,-10,1153),438),(3,12,(0,-18,947),557),(4,155,(0,0,1010),616)]:
  save(render(p,ff,a,scale,920,760,ctr,'clay'),k+'-detail'+str(idx),96)
 if not ref:
  sub=r.filt(d,['Dress'])
  if k in ('R0','R1'):sub=np.vstack([sub,sewn])
  save(render(p,sub,12,258,920,760,(0,0,1347),'clay'),k+'-detail5',96)
  save(render(p,sub,-13,442,920,760,(0,-21,932),'clay'),k+'-detail6',96)
 ff=d['f'] if ref else np.load(U/f'tris{k}.npy',mmap_mode='r')[37]
 v=d['v'][d['frames'].tolist().index(37)]
 flag=np.isin(lab,r.clothlist(k))[ff].all(1)
 col=np.tile(np.array([126,142,160],'f'),(len(ff),1))
 colors=np.array([[64,125,152],[57,183,162],[251,214,117],[243,141,65],[223,57,61]],'f')
 old=r.stress(d['v'][1],ff[flag])
 rat=np.where(old>2.,r.stress(v,ff[flag])/old,1.).max(1)
 col[flag]=colors[np.searchsorted(np.array([1.12,1.25,1.5,2.],'f'),rat,side='right')]
 save(render(v,ff,0,630,920,760,(0,0,1250),'heat',facecolors=col),k+'-hot37',97)
 print(k,'ok',flush=True)
