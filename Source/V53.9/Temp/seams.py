from pathlib import Path
import numpy as np,sys,os
R=Path(__file__).resolve().parents[1];U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
from ctx538 import *
ns=['0940','0938','0939','0943','0937']
ang=np.deg2rad(39.)
T=np.array([[np.cos(ang),np.sin(ang),0.],[0.,0.,-1.],[np.sin(ang),-np.cos(ang),0]])
def proj(p):return (p-[0,-60,1270])@T.T*848/770+[424,327,0]
def openedge(b):
 E=np.vstack([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);u,idx,l=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
 return E[idx[l==1]]

sc,oo,src=begin(p8,'W1')
for f in [37,0,171,130]:
 activate(sc,f);dg=C.evaluated_depsgraph_get();pack={}
 for i,n in enumerate(ns+['0972']):
  ob=oo[n];p,t=geom(ob,dg);pack[n]=p;pack['t'+n]=t
  if f==37:print(n,len(p),len(t),ob.hide_render,ob.data.materials[0].name,ob.matrix_world)
 np.savez(U/('seam%d.npz'%f),**pack)

